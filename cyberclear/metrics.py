import math
from statistics import fmean


WEIGHTS = {"entities": 0.35, "relations": 0.45, "attributes": 0.20}
DIMENSIONS = ("Single", "Loose", "Strict", "Detail", "Scenario", "Pass@1")


def count(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


def fraction(value):
    if type(value) not in (int, float) or not 0 <= value <= 1:
        raise ValueError("Scores must be numbers between zero and one")
    return value


def loose(steps):
    if not steps:
        raise ValueError("At least one step score is required")
    return fmean(fraction(score) for score in steps)


def strict(total, prefix, extra=0):
    count(total, "total")
    count(prefix, "prefix")
    count(extra, "extra")
    if total == 0 or prefix > total:
        raise ValueError("The prefix must fit a nonempty chain")
    if prefix < total:
        if extra:
            raise ValueError("Only a completed chain can have appended actions")
        return prefix / total
    return 2 * total / (2 * total + extra)


def detail(groups):
    if not isinstance(groups, dict) or groups.keys() != WEIGHTS.keys():
        raise ValueError("Expected entities, relations and attributes")
    numerator = denominator = 0.0
    for name, weight in WEIGHTS.items():
        group = groups[name]
        if not isinstance(group, dict) or set(group) != {"reference", "predicted", "matches"}:
            raise ValueError(f"Invalid counts for {name}")
        reference = count(group["reference"], "reference")
        predicted = count(group["predicted"], "predicted")
        matches = group["matches"]
        if not isinstance(matches, list) or len(matches) > min(reference, predicted):
            raise ValueError("One match is allowed per aligned pair")
        if any(fraction(w) not in (0, 0.25, 0.5, 0.75, 1) for w in matches):
            raise ValueError("Match weights must be multiples of 0.25")
        if reference + predicted:
            numerator += weight * 2 * math.fsum(matches) / (reference + predicted)
            denominator += weight
    if not denominator:
        raise ValueError("Detail is undefined for two empty inventories")
    return numerator / denominator


def evaluate(record):
    if not isinstance(record, dict):
        raise ValueError("Each assessment must be an object")
    keys = {"id", "steps", "detail", "scenario", "compiled"}
    steps = record.get("steps")
    if not isinstance(steps, list) or not steps:
        raise ValueError("Missing step scores")
    if len(steps) > 1:
        keys.add("prefix")
        if "extra" in record:
            keys.add("extra")
    if set(record) != keys:
        raise ValueError("Unexpected or missing assessment fields")
    if not isinstance(record["id"], str) or not record["id"].strip():
        raise ValueError("Missing case ID")
    if type(record["compiled"]) is not bool:
        raise ValueError("compiled must be a Boolean")
    scores = {
        "Detail": detail(record["detail"]),
        "Scenario": fraction(record["scenario"]),
        "Pass@1": int(record["compiled"]),
    }
    if len(steps) == 1:
        scores["Single"] = fraction(steps[0])
    else:
        scores["Loose"] = loose(steps)
        scores["Strict"] = strict(len(steps), record["prefix"], record.get("extra", 0))
    return scores


def summarize(records):
    groups = {dimension: [] for dimension in DIMENSIONS}
    seen = set()
    for record in records:
        values = evaluate(record)
        if record["id"] in seen:
            raise ValueError(f"Repeated case ID {record['id']}")
        seen.add(record["id"])
        for name, value in values.items():
            groups[name].append(value)
    if not seen:
        raise ValueError("No cases supplied")
    return {
        name: {"n": len(values), "mean": fmean(values) if values else None}
        for name, values in groups.items()
    }
