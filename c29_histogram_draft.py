"""C29 G3 histogram comparator draft. Not integrated, preregistered or tested.
The caller must reject duplicate JSON keys during parsing; dicts hide duplicates.
Keep strict verification default and preserve all existing candidate/static checks.
"""

def compare_histograms(report, replay, bins, total):
	"""Return (status, replay-minus-report deltas), not a verdict."""
	if type(bins) is not int or bins < 1 or type(total) is not int or total < 0:
		raise ValueError("invalid bins or total")
	if type(report) is not dict or type(replay) is not list or len(replay) != bins:
		raise ValueError("invalid histogram shape")
	counts = [0] * bins
	for key, value in report.items():
		if type(key) is not str or len(key) > len(str(bins - 1)) or not key.isascii() or not key.isdecimal():
			raise ValueError("invalid bin key")
		index = int(key)
		if str(index) != key or index >= bins or type(value) is not int or value < 0:
			raise ValueError("invalid histogram entry")
		counts[index] = value
	if any(type(v) is not int or v < 0 for v in replay):
		raise ValueError("invalid replay histogram count")
	if sum(counts) != total or sum(replay) != total:
		raise ValueError("histogram total differs from range")
	deltas = [(i, replay[i] - counts[i]) for i in range(bins) if replay[i] != counts[i]]
	if not deltas:
		return "exact", deltas
	if len(deltas) == 2 and deltas[1][0] - deltas[0][0] == 1 and abs(deltas[0][1]) == 1 and deltas[1][1] == -deltas[0][1]:
		return "bounded", deltas
	return "different", deltas