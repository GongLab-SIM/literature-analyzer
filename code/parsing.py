"""Convert model responses into screening decisions or structured data."""
import json
import re

SCREENING_TASKS = ("screening", "fine_screening")


def parse_screening(task, text, evidence=None):
    """Read the decision and any evidence locations required by the prompt."""
    text = text.strip()
    if task not in SCREENING_TASKS:
        raise ValueError(f"Unknown task: {task}")

    match = re.match(r"(true|false)\b", text, re.I)
    if not match:
        raise ValueError("Expected a response beginning with True or False.")
    result = {"prediction": match.group(1).lower() == "true"}
    if task == "fine_screening" and result["prediction"] and evidence:
        pattern = r";\s*".join(re.escape(label) + r" at (.+?)" for label in evidence.values())
        locations = re.fullmatch(r"True:\s*" + pattern, text, re.I)
        if not locations:
            raise ValueError("Expected evidence locations for " + ", ".join(evidence.values()))
        placeholders = {"", "none", "n/a", "unknown", "false", "-"}
        for name, location in zip(evidence, locations.groups()):
            if location.strip().rstrip(".").strip().casefold() in placeholders:
                raise ValueError(f"Invalid evidence location for {name}: {location}")
            result[name] = location
    return result


def parse_synthesis(text, fields):
    """Return the requested fields with their original values."""
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.S | re.I)
    data = json.loads(fenced.group(1) if fenced else text)
    if not fields:
        raise ValueError("The synthesis prompt must define FIELDS.")
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    for field in fields:
        if not isinstance(data.get(field), str):
            raise ValueError(f"Expected a string for {field!r}.")
    return {field: data[field] for field in fields}


def parse_response(task, text, prompt=None):
    """Parse a reply using the output definitions from the selected prompt."""
    prompt = prompt or {}
    if task == "synthesis":
        return parse_synthesis(text, prompt.get("FIELDS"))
    return parse_screening(task, text, prompt.get("EVIDENCE"))
