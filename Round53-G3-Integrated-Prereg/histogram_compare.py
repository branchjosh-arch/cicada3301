"""Experimental histogram classifier; exact verification remains default."""
def reject_duplicate_keys(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key: %r" % key)
        out[key] = value
    return out

import math

def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("nonfinite JSON number")
    return number

def reject_nonfinite(value):
    raise ValueError("nonfinite JSON constant: %s" % value)

def histogram_counts(report, bins, total):
    if type(bins) is not int or bins < 1 or type(total) is not int or total < 0:
        raise ValueError("invalid bins or total")
    if type(report) is not dict:
        raise ValueError("invalid histogram shape")
    counts = [0] * bins
    for key, value in report.items():
        if type(key) is not str or len(key) > len(str(bins - 1)) or not key.isascii() or not key.isdecimal():
            raise ValueError("invalid bin key")
        index = int(key)
        if str(index) != key or index >= bins or type(value) is not int or value < 0:
            raise ValueError("invalid histogram entry")
        counts[index] = value
    if sum(counts) != total:
        raise ValueError("reported histogram total differs from range")
    return counts

def compare_histograms(report, replay, bins, total):
    counts = histogram_counts(report, bins, total)
    if type(replay) is not list or len(replay) != bins:
        raise ValueError("invalid replay histogram shape")
    if any(type(v) is not int or v < 0 for v in replay):
        raise ValueError("invalid replay histogram count")
    if sum(replay) != total:
        raise ValueError("replay histogram total differs from range")
    deltas = [(i, replay[i] - counts[i]) for i in range(bins) if replay[i] != counts[i]]
    if not deltas:
        return "exact", deltas
    if len(deltas) == 2 and deltas[1][0] - deltas[0][0] == 1 and abs(deltas[0][1]) == 1 and deltas[1][1] == -deltas[0][1]:
        return "bounded", deltas
    return "different", deltas
