"""SSOT configuration loader and guard for config/thresholds.yaml (P0-04)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple
import ast
import hashlib
import json
import re


class ConfigValidationError(ValueError):
    """Raised when thresholds.yaml violates structural, type, or governance lock rules."""


class LockedThresholdError(PermissionError):
    """Raised when a null == OWNER_APPROVAL_PENDING / LOCKED threshold is read as active."""


# 8 immutable Phase-1 / v7.1 security locks that cannot be unlocked by unapproved code
IMMUTABLE_SECURITY_LOCKS: Dict[str, Tuple[Tuple[str, ...], Any]] = {
    "LIVE_EXECUTION_ALLOWED": (("feature_flags", "LIVE_EXECUTION_ALLOWED"), False),
    "AUTO_EXECUTE_DEFAULT": (("execution_modes", "AUTO_EXECUTE_DEFAULT"), False),
    "PHASE_1_CORE_ONLY": (("feature_flags", "PHASE_1_CORE_ONLY"), True),
    "ENABLE_PYRAMIDING": (("feature_flags", "ENABLE_PYRAMIDING"), False),
    "ENABLE_ASYMMETRIC_TPSL": (("feature_flags", "ENABLE_ASYMMETRIC_TPSL"), False),
    "ENABLE_CAPITAL_ROTATION": (("feature_flags", "ENABLE_CAPITAL_ROTATION"), False),
    "ENABLE_S_VOLUME_INST": (("feature_flags", "ENABLE_S_VOLUME_INST"), False),
    "ENABLE_S_VALUATION": (("feature_flags", "ENABLE_S_VALUATION"), False),
}


def _strip_yaml_comment(line: str) -> str:
    in_single = False
    in_double = False
    for i, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            return line[:i]
    return line


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if s in ("null", "Null", "NULL", "~", ""):
        return None
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        try:
            return ast.literal_eval(s)
        except Exception:
            return [_parse_scalar(part) for part in inner.split(",")]
    if re.fullmatch(r"[-+]?\d+", s):
        return int(s)
    if re.fullmatch(r"[-+]?\d+\.\d+", s):
        return float(s)
    return s


def parse_yaml_minimal(text: str) -> Dict[str, Any]:
    """Pure-Python deterministic parser for thresholds.yaml (uses PyYAML if available)."""
    try:
        import yaml  # type: ignore

        loaded = yaml.safe_load(text)
        if not isinstance(loaded, dict):
            raise ConfigValidationError("YAML root must be a mapping")
        return loaded
    except ImportError:
        pass

    root: Dict[str, Any] = {}
    stack: List[Tuple[int, Any]] = [(-1, root)]
    raw_lines = text.splitlines()
    idx = 0
    while idx < len(raw_lines):
        cleaned = _strip_yaml_comment(raw_lines[idx]).rstrip()
        idx += 1
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        stripped = cleaned.strip()

        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]

        if stripped.startswith("- "):
            item_val = _parse_scalar(stripped[2:])
            if not isinstance(parent, list):
                raise ConfigValidationError(f"Unexpected list item at indent {indent}: {stripped}")
            parent.append(item_val)
            continue

        if ":" not in stripped:
            raise ConfigValidationError(f"Malformed YAML line: {stripped}")
        key, rest = stripped.split(":", 1)
        key = key.strip()
        rest = rest.strip()

        if rest == "":
            # Peek next non-empty line to decide list vs dict
            next_is_list = False
            j = idx
            while j < len(raw_lines):
                nxt = _strip_yaml_comment(raw_lines[j]).strip()
                if nxt:
                    next_is_list = nxt.startswith("- ")
                    break
                j += 1
            container: Any = [] if next_is_list else {}
            if not isinstance(parent, dict):
                raise ConfigValidationError(f"Expected mapping parent for key {key}")
            parent[key] = container
            stack.append((indent, container))
        else:
            if not isinstance(parent, dict):
                raise ConfigValidationError(f"Expected mapping parent for key {key}")
            parent[key] = _parse_scalar(rest)
    return root


def get_nested(cfg: Dict[str, Any], path: Iterable[str]) -> Any:
    cur: Any = cfg
    for part in path:
        if not isinstance(cur, dict) or part not in cur:
            raise ConfigValidationError(f"MISSING_CONFIG_KEY: {'.'.join(path)}")
        cur = cur[part]
    return cur


def validate_hysteresis_confirm_bars(value: Any) -> Optional[int]:
    """Validate ODR-06 HYSTERESIS_CONFIRM_EOD_BARS: strictly only {None, 1, 2}."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value not in (1, 2):
        raise ConfigValidationError(
            f"INVALID_HYSTERESIS_CONFIRM_EOD_BARS: expected None, 1, or 2; got {value!r}"
        )
    return value


def require_unlocked(cfg: Dict[str, Any], path: Iterable[str]) -> Any:
    """Enforce P0-04 null == OWNER_APPROVAL_PENDING -> LOCKED (no silent numeric fallback)."""
    path_list = list(path)
    val = get_nested(cfg, path_list)
    if val is None:
        raise LockedThresholdError(
            f"OWNER_APPROVAL_PENDING_LOCKED: '{'.'.join(path_list)}' is null"
        )
    return val


def is_locked(cfg: Dict[str, Any], path: Iterable[str]) -> bool:
    return get_nested(cfg, path) is None


def compute_config_hash(cfg: Dict[str, Any]) -> str:
    canonical = json.dumps(cfg, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify_immutable_security_locks(cfg: Dict[str, Any]) -> Dict[str, bool]:
    violations: List[str] = []
    snapshot: Dict[str, bool] = {}
    for flag_name, (path, expected) in IMMUTABLE_SECURITY_LOCKS.items():
        actual = get_nested(cfg, path)
        snapshot[flag_name] = bool(actual)
        if actual is not expected:
            violations.append(f"{flag_name}={actual!r} (expected {expected!r})")
    if violations:
        raise ConfigValidationError(
            "SECURITY_LOCK_VIOLATION: " + ", ".join(violations)
        )
    return snapshot


@dataclass(frozen=True)
class ThresholdsBundle:
    raw: Dict[str, Any]
    config_hash: str
    security_locks: Dict[str, bool]
    source_path: str

    def get(self, *path: str) -> Any:
        return get_nested(self.raw, path)

    def require(self, *path: str) -> Any:
        return require_unlocked(self.raw, path)

    def is_locked(self, *path: str) -> bool:
        return is_locked(self.raw, path)


def load_thresholds(path: str | Path = "config/thresholds.yaml", enforce_locks: bool = True) -> ThresholdsBundle:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"SSOT_YAML_NOT_FOUND: {p}")
    raw = parse_yaml_minimal(p.read_text(encoding="utf-8"))

    # Validate structural constraints
    sat_draft = get_nested(raw, ("sat", "v7_draft_proposals_pending_owner_approval"))
    hyst = get_nested(sat_draft, ("schema_and_hysteresis_ak05", "HYSTERESIS_CONFIRM_EOD_BARS"))
    validate_hysteresis_confirm_bars(hyst)

    locks = (
        verify_immutable_security_locks(raw)
        if enforce_locks
        else {k: bool(get_nested(raw, path_t)) for k, (path_t, _) in IMMUTABLE_SECURITY_LOCKS.items()}
    )
    return ThresholdsBundle(
        raw=raw,
        config_hash=compute_config_hash(raw),
        security_locks=locks,
        source_path=str(p),
    )
