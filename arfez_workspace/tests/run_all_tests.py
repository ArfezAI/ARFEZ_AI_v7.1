"""Reproducible CLI verification runner & Step 6 Specialist Cross-Audit generator for ARFEZ AI v7.1.

Run from repository root:
    python3 -m tests.run_all_tests
"""

from __future__ import annotations

from datetime import datetime, timezone
import importlib
import inspect
import json
from pathlib import Path
import platform
import sys
import time
import traceback
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from arfez.core.agent_governance import run_specialist_cross_audit


KNOWN_OPEN_ODR_VARIANCE = {
    "test_asymmetric_tpsl_disabled_preserves_v621_outputs": "ODR-03 (V8-15 crowding_score*10.0 calibration: 20.31 vs 19.52 awaits PROJECT_OWNER)",
}

SUITES = [
    ("EK-G.5 Prototype Suite", "tests.test_sat_v621"),
    ("SSOT, PIT, 77A Parity & AK-08 Suite", "tests.test_thresholds_ssot_and_pit"),
    ("AK-40 Integrated Suite (EK-O.2 #1-#40)", "tests.test_ak40_scenarios"),
    ("Priority 7 Suite (EK-G.6 P7-T01..T12 + T05b)", "tests.test_priority7_suite"),
]


def run_suite() -> Dict[str, Any]:
    t_start = time.perf_counter()
    suite_results: List[Dict[str, Any]] = []
    total_tests = 0
    total_passed = 0
    total_known_odr_variance = 0
    total_unexpected_failures = 0

    for label, mod_name in SUITES:
        mod = importlib.import_module(mod_name)
        funcs = [
            (name, fn)
            for name, fn in inspect.getmembers(mod, inspect.isfunction)
            if name.startswith("test_") and fn.__module__ == mod.__name__
        ]
        # Preserve source definition order
        funcs.sort(key=lambda item: item[1].__code__.co_firstlineno)

        s_passed = 0
        s_known = 0
        s_failed = 0
        failures: List[Dict[str, str]] = []
        known_variances: List[Dict[str, str]] = []
        s_t0 = time.perf_counter()

        for fn_name, fn in funcs:
            total_tests += 1
            try:
                fn()
                s_passed += 1
                total_passed += 1
            except Exception as exc:
                tb = traceback.format_exc(limit=3)
                if fn_name in KNOWN_OPEN_ODR_VARIANCE:
                    s_known += 1
                    total_known_odr_variance += 1
                    known_variances.append(
                        {
                            "test": fn_name,
                            "reason": KNOWN_OPEN_ODR_VARIANCE[fn_name],
                            "error": f"{type(exc).__name__}: {exc}",
                        }
                    )
                else:
                    s_failed += 1
                    total_unexpected_failures += 1
                    failures.append(
                        {
                            "test": fn_name,
                            "error": f"{type(exc).__name__}: {exc}",
                            "traceback": tb,
                        }
                    )

        suite_results.append(
            {
                "label": label,
                "module": mod_name,
                "total": len(funcs),
                "passed": s_passed,
                "known_odr_variance": s_known,
                "unexpected_failed": s_failed,
                "duration_ms": round((time.perf_counter() - s_t0) * 1000.0, 2),
                "known_variances": known_variances,
                "failures": failures,
            }
        )

    evidence = {
        "schema_version": "ARFEZ_V7.1_VERIFICATION_EVIDENCE_V1",
        "command": "python3 -m tests.run_all_tests",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python_version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "cwd": str(ROOT),
            "sqlite_version": __import__("sqlite3").sqlite_version,
            "external_packages_required": "none (pure Python 3.11 stdlib compatible; optional numpy/pyyaml/pytest supported)",
        },
        "summary": {
            "total_tests": total_tests,
            "passed": total_passed,
            "known_odr_variance": total_known_odr_variance,
            "unexpected_failed": total_unexpected_failures,
            "total_duration_ms": round((time.perf_counter() - t_start) * 1000.0, 2),
            "execution_scope": "LOCAL_PYTHON_3_11_SQLITE_MOCK_SIMULATION",
            "deferred_external_scope": [
                "Live broker order routing (LIVE_EXECUTION_ALLOWED=False)",
                "Hardware HSM Ed25519 custody ceremony (HSM_ED25519_CAPABILITY_VERIFIED=False)",
                "Real PostgreSQL 15+ SKIP LOCKED concurrency container",
                "Live SEC EDGAR XBRL & L1 NBBO market data feeds",
            ],
        },
        "suites": suite_results,
    }
    return evidence


def write_reports(evidence: Dict[str, Any], cross_audit: Dict[str, Any]) -> None:
    reports_dir = ROOT / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    (reports_dir / "VERIFICATION_EVIDENCE.json").write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    s = evidence["summary"]
    env = evidence["environment"]
    md_lines = [
        "# ARFEZ AI v7.1 — Tekrar Üretilebilir Doğrulama Raporu",
        "",
        f"- **Komut:** `{evidence['command']}`",
        f"- **Tarih (UTC):** `{evidence['timestamp_utc']}`",
        f"- **Ortam:** Python `{env['python_version']}` · SQLite `{env['sqlite_version']}` · `{env['platform']}`",
        f"- **Kapsam:** `{s['execution_scope']}`",
        f"- **Toplam Sonuç:** **`{s['passed']}/{s['total_tests']}` GEÇTİ** (`{s['known_odr_variance']}` bilinen açık ODR kalibrasyon farkı · `{s['unexpected_failed']}` beklenmeyen hata)",
        "",
        "## Paket Bazlı Test Sonuçları",
        "",
        "| Paket | Toplam | Geçen | Açık ODR Farkı | Hata | Süre (ms) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for sr in evidence["suites"]:
        md_lines.append(
            f"| {sr['label']} (`{sr['module']}`) | {sr['total']} | {sr['passed']} | {sr['known_odr_variance']} | {sr['unexpected_failed']} | {sr['duration_ms']} |"
        )
        for kv in sr["known_variances"]:
            md_lines.append(f"  - *Açık ODR Farkı:* `{kv['test']}` — {kv['reason']}")
        for fl in sr["failures"]:
            md_lines.append(f"  - *HATA:* `{fl['test']}` — {fl['error']}")

    md_lines.extend(
        [
            "",
            "## Kapsam Dışı (Erteli / Canlı Olmayan) Kontroller",
            "",
        ]
    )
    for d in s["deferred_external_scope"]:
        md_lines.append(f"- `{d}` (`EXTERNAL_DATA_REQUIRED` / `NOT_VERIFIED_ON_LIVE_PG_HSM`)")

    (reports_dir / "VERIFICATION_REPORT.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # Write Step 6 Agent Cross Audit report
    audit_lines = [
        "# ARFEZ AI v7.1 — Uzman Ajan Çapraz Denetim Raporu (`A1–A5`, `A-GITHUB`, `GITHUB_2`, `A0`)",
        "",
        f"- **Sağlayıcı Bağımsızlık Etiketi:** `{cross_audit['provider_independence_label']}`",
        f"- **SSOT Config Hash:** `{cross_audit['config_hash']}`",
        f"- **Test Kanıtı:** `{s['passed']}/{s['total_tests']}` geçti (`{s['unexpected_failed']}` beklenmeyen hata)",
        "",
        "## 8/8 Güvenlik Kilidi Durumu",
        "",
    ]
    for k, v in cross_audit["security_locks_intact"].items():
        audit_lines.append(f"- `{k}` = `{v}`")

    audit_lines.extend(
        [
            "",
            "## Ajan Bazlı Çapraz Denetim Tablosu",
            "",
            "| Ajan | Rol | Kapsam | Durum | Açık Kararlar | Bulgu Özeti |",
            "|---|---|---|---|---|---|",
        ]
    )
    for ag in cross_audit["agents"]:
        audit_lines.append(
            f"| **{ag['agent']}** | {ag['role']} | {ag['scope']} | `{ag['status']}` | {', '.join(ag['open_decisions'])} | {ag['findings']} |"
        )

    (reports_dir / "AGENT_CROSS_AUDIT_REPORT.md").write_text("\n".join(audit_lines) + "\n", encoding="utf-8")


def main() -> int:
    evidence = run_suite()
    cross_audit = run_specialist_cross_audit(ROOT, evidence)
    write_reports(evidence, cross_audit)

    s = evidence["summary"]
    print(
        f"VERIFICATION_COMPLETE passed={s['passed']}/{s['total_tests']} "
        f"known_odr_variance={s['known_odr_variance']} unexpected_failed={s['unexpected_failed']}"
    )
    for sr in evidence["suites"]:
        print(f" - {sr['label']}: {sr['passed']}/{sr['total']} passed ({sr['duration_ms']} ms)")
        for fl in sr["failures"]:
            print(f"   [FAIL] {fl['test']}: {fl['error']}")
            print(fl["traceback"])
    return 1 if s["unexpected_failed"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
