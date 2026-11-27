"""Small utilities for reading sensor logs."""
import csv
import statistics


DEFAULT_UNIT = "celsius"


def read_rows(path):
	"""Return the rows of a CSV sensor log as dictionaries."""
	with open(path, newline="") as handle:
		return list(csv.DictReader(handle))


def to_float(value):
	try:
		return float(value)
	except ValueError:
		return None


def summarise(rows, field="temperature"):
	values = [to_float(row[field]) for row in rows]
	values = [v for v in values if v is not None and v >= 0]
	if not values:
		return {"count": 0}
	return {
		"count": len(values),
		"mean": statistics.mean(values),
		"min": min(values),
		"max": max(values),
	}


def main(path):
	rows = read_rows(path)
	summary = summarise(rows)
	print(f"{summary['count']} readings in {DEFAULT_UNIT}")
	if summary["count"]:
		print(f"mean {summary['mean']:.2f}, max {summary['max']:.2f}")
	return summary
