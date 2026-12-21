"""Zero-dependency numpy compatibility layer so arfez.core runs on both pure Python 3.11 and numpy environments."""

from __future__ import annotations

import math
from typing import Any, Iterable, List, Sequence

try:
    import numpy as _real_np  # type: ignore
except ImportError:  # pragma: no cover - pure stdlib fallback
    _real_np = None

nan = float("nan")


def _flatten(seq: Any) -> List[float]:
    if isinstance(seq, (int, float)):
        return [float(seq)]
    return [float(x) for x in seq]


def clip(val: Any, lo: float, hi: float) -> float:
    x = float(val)
    if math.isnan(x):
        return nan
    return max(float(lo), min(float(hi), x))


def mean(seq: Sequence[float]) -> float:
    if _real_np is not None:
        return float(_real_np.mean(seq))
    vals = _flatten(seq)
    if not vals:
        return nan
    return sum(vals) / len(vals)


def median(seq: Sequence[float]) -> float:
    if _real_np is not None:
        return float(_real_np.median(seq))
    vals = sorted(_flatten(seq))
    n = len(vals)
    if n == 0:
        return nan
    mid = n // 2
    if n % 2 == 1:
        return vals[mid]
    return 0.5 * (vals[mid - 1] + vals[mid])


def percentile(seq: Sequence[float], q: float) -> float:
    if _real_np is not None:
        return float(_real_np.percentile(seq, q))
    vals = sorted(_flatten(seq))
    n = len(vals)
    if n == 0:
        return nan
    if n == 1:
        return vals[0]
    pos = (float(q) / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    frac = pos - lo
    return vals[lo] * (1.0 - frac) + vals[hi] * frac


def std(seq: Sequence[float], ddof: int = 0) -> float:
    if _real_np is not None:
        return float(_real_np.std(seq, ddof=ddof))
    vals = _flatten(seq)
    n = len(vals)
    if n == 0 or n <= ddof:
        return nan
    m = sum(vals) / n
    var = sum((x - m) ** 2 for x in vals) / (n - ddof)
    return math.sqrt(var)


def count_distribution_days(closes: Sequence[float], volumes: Sequence[float], drop_pct: float) -> int:
    if _real_np is not None:
        c = _real_np.asarray(closes, dtype=float)
        v = _real_np.asarray(volumes, dtype=float)
        rets = (c[1:] - c[:-1]) / _real_np.where(c[:-1] > 0, c[:-1], _real_np.nan)
        return int(_real_np.nansum((rets <= float(drop_pct)) & (v[1:] > v[:-1])))
    count = 0
    for i in range(1, len(closes)):
        c_prev = float(closes[i - 1])
        c_curr = float(closes[i])
        if c_prev > 0 and not (math.isnan(c_prev) or math.isnan(c_curr)):
            ret = (c_curr - c_prev) / c_prev
            if ret <= float(drop_pct) and float(volumes[i]) > float(volumes[i - 1]):
                count += 1
    return count


def mad_centered_scale(values: Iterable[float]) -> float:
    vals = _flatten(list(values))
    if not vals:
        return nan
    med = median(vals)
    abs_devs = [abs(x - med) for x in vals]
    mad = median(abs_devs) * 1.4826
    return mad if mad > 1e-9 else std(vals)
