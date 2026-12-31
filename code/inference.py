"""Preview a prompt locally or run one paper through a language model."""
import argparse
import ast
import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from parsing import SCREENING_TASKS, parse_response

MODEL_ID = "gpt-5.6-sol"
TEMPERATURE = 0
REASONING_EFFORT = "none"

TASKS = (*SCREENING_TASKS, "synthesis")


def _valid_names(names):
    return all(isinstance(name, str) and name.strip() for name in names)


def _unique_names(names):
    return _valid_names(names) and len(names) == len(set(names))


def load_prompt(path):
    """Read prompt text and output definitions without executing the Python file."""
    source = Path(path).read_text(encoding="utf-8-sig")
    module = ast.parse(source, filename=str(path))
    statements = module.body
    if ast.get_docstring(module) is not None:
        statements = statements[1:]

    prompt = {}
    for statement in statements:
        if not isinstance(statement, ast.Assign) or len(statement.targets) != 1:
            raise ValueError("Use a separate assignment for each prompt setting.")
        name = ast.unparse(statement.targets[0])
        if name not in {"SYSTEM_PROMPT", "USER_PROMPT", "FIELDS", "EVIDENCE"} or name in prompt:
            raise ValueError(f"Unknown or repeated prompt setting: {name}")
        prompt[name] = ast.literal_eval(statement.value)

    for name in ("SYSTEM_PROMPT", "USER_PROMPT"):
        text = prompt.get(name)
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{name} must be a nonempty string.")
        prompt[name] = text.strip()
    if "{paper}" not in prompt["USER_PROMPT"]:
        raise ValueError("USER_PROMPT needs a {paper} placeholder.")

    if "FIELDS" in prompt:
        fields = prompt["FIELDS"]
        if not isinstance(fields, list) or not fields or not _unique_names(fields):
            raise ValueError("FIELDS must be a nonempty list of unique field names.")
    if "EVIDENCE" in prompt:
        labels = prompt["EVIDENCE"]
        if not isinstance(labels, dict) or "prediction" in labels:
            raise ValueError("EVIDENCE must map output names to labels. The key 'prediction' is reserved.")
        if not _valid_names(labels) or not _unique_names(labels.values()):
            raise ValueError("Use nonempty output names and unique evidence labels.")
    return prompt


def load_paper(path):
    """Load a paper from JSON or Elsevier full-text XML."""
    path = Path(path)
    if path.suffix.lower() != ".xml":
        record = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(record, dict):
            raise ValueError("Expected one paper as a JSON object.")
        return record

    article = ET.parse(path).find(".//{*}serial-item/{*}article")
    if article is None:
        raise ValueError("Expected an Elsevier XML document with a journal article.")

    def text(element):
        return "".join(element.itertext()).strip() if element is not None else ""

    def rows(table, group):
        return [
            [text(cell) for cell in row.findall("{*}entry")]
            for row in table.findall(f".//{{*}}{group}/{{*}}row")
        ]

    def caption(item):
        return {"label": text(item.find("{*}label")), "caption": text(item.find("{*}caption"))}

    sections = [
        {
            "number": text(section.find("{*}label")),
            "heading": text(section.find("{*}section-title")),
            "paragraphs": [text(p) for p in section.findall("{*}para")],
        }
        for section in article.findall(".//{*}section")
    ]
    tables = [
        {**caption(table), "headers": rows(table, "thead"), "rows": rows(table, "tbody")}
        for table in article.findall(".//{*}table")
    ]
    return {
        "doi": text(article.find("{*}item-info/{*}doi")),
        "title": text(article.find("{*}head/{*}title")),
        "abstract": text(article.find("{*}head/{*}abstract")),
        "keywords": [text(k) for k in article.findall("{*}head//{*}keyword")],
        "sections": sections,
        "tables": tables,
        "figures": [caption(fig) for fig in article.findall(".//{*}figure")],
    }


def prepare(task, record, prompt, *, model=None, base_url=None):
    """Build a model request using a prompt file or dictionary."""
    if task not in TASKS:
        raise ValueError(f"Unknown task: {task}")
    if not isinstance(prompt, dict):
        prompt = load_prompt(prompt)
    if task == "synthesis" and "FIELDS" not in prompt:
        raise ValueError("Define FIELDS in the synthesis prompt.")
    if "FIELDS" in prompt and task != "synthesis":
        raise ValueError("This prompt requires the synthesis task.")
    if "EVIDENCE" in prompt and task != "fine_screening":
        raise ValueError("This prompt requires the fine_screening task.")

    inputs = ["title", "abstract"]
    if task in {"fine_screening", "synthesis"}:
        inputs.extend(["keywords", "sections", "tables", "figures"])
    paper = {name: record[name] for name in inputs}
    messages = [
        {"role": "system", "content": prompt["SYSTEM_PROMPT"]},
        {"role": "user", "content": prompt["USER_PROMPT"].replace("{paper}", str(paper))},
    ]
    if base_url is not None:
        if not model:
            raise ValueError("Specify --model when using --base-url.")
        return {"model": model, "messages": messages, "temperature": TEMPERATURE}

    body = {"model": model or MODEL_ID, "input": messages, "store": False}
    if body["model"] == MODEL_ID:
        body.update(temperature=TEMPERATURE, reasoning={"effort": REASONING_EFFORT})
    return body


def endpoint(base_url):
    """Use OpenAI Responses by default or Chat Completions on a specified server."""
    if base_url is None:
        return "https://api.openai.com/v1/responses"
    url = urlsplit(base_url)
    if not url.hostname or url.username is not None or url.query or url.fragment:
        raise ValueError("Use a base URL without credentials, query parameters or fragments.")
    local = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if url.scheme != "https" and not (local and url.scheme == "http"):
        raise ValueError("Use HTTPS for a remote server or HTTP for a local server.")
    return base_url.rstrip("/") + "/chat/completions"


def submit(body, *, base_url=None, api_key=None):
    """Send one request and return the model's text."""
    url = endpoint(base_url)
    use_openai = base_url is None
    message_field = "input" if use_openai else "messages"
    if message_field not in body:
        raise ValueError("Use the same server for preparing and sending a request.")
    if api_key is None:
        api_key = os.getenv("OPENAI_API_KEY" if use_openai else "MODEL_API_KEY")
    if use_openai and not api_key:
        raise ValueError("Set OPENAI_API_KEY to run a model on OpenAI.")

    http = Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    if api_key:
        http.add_unredirected_header("Authorization", f"Bearer {api_key}")
    with urlopen(http, timeout=90) as response:
        payload = json.load(response) or {}

    if use_openai:
        complete = payload.get("status") == "completed"
        text = "".join(
            part.get("text") or ""
            for item in payload.get("output") or [] if item
            for part in item.get("content") or [] if part and part.get("type") == "output_text"
        )
    else:
        choices = payload.get("choices")
        choice = (choices[0] or {}) if choices else {}
        complete = choice.get("finish_reason") in (None, "stop")
        text = (choice.get("message") or {}).get("content")

    if not complete or not isinstance(text, str) or not text.strip():
        raise ValueError("Expected a complete, nonempty model response.")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["preview", "run"],
                        help="preview prints the request locally. run sends it and may incur charges.")
    parser.add_argument("--task", choices=TASKS, required=True, metavar="TASK",
                        help="Choose from " + ", ".join(TASKS) + ".")
    parser.add_argument("--prompt", type=Path, required=True,
                        help="Path to the .py file with the prompt and its output format.")
    parser.add_argument("--input", type=Path, required=True, help="One paper in JSON or Elsevier XML format.")
    parser.add_argument("--model", help=f"Model identifier. The default on OpenAI is {MODEL_ID}.")
    parser.add_argument("--base-url", help="Chat Completions server, e.g. http://localhost:8000/v1.")
    args = parser.parse_args()
    try:
        record = load_paper(args.input)
        prompt = load_prompt(args.prompt)
        body = prepare(args.task, record, prompt, model=args.model, base_url=args.base_url)
        if args.action == "preview":
            result = {"url": endpoint(args.base_url), "body": body}
        else:
            text = submit(body, base_url=args.base_url)
            try:
                parsed = parse_response(args.task, text, prompt)
            except ValueError as exc:
                raise ValueError(f"{exc}\nModel reply:\n{text}") from exc
            result = {"response": text, "parsed": parsed}
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, ET.ParseError) as exc:
        parser.exit(1, f"{args.task} failed: {exc}\n")


if __name__ == "__main__":
    main()
