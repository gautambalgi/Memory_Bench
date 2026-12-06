"""Run controlled memory interventions for the Harbor release case study."""

import argparse
import json
import random
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from openai import OpenAI, OpenAIError

from memorybench.config import Settings

DEFAULT_SPEC = Path("scenarios/software-release-memory-attribution.md")
SNAPSHOT = "gpt-5-nano-2025-08-07"
PILOT = {"T02": "M03", "T04": "M05", "T06": "M07"}
# Machine-readable substitute expectations for the replacement table.
REPLACEMENT_CHECKS = {
    "M03": {
        "T01": {},
        "T02": {
            "required_approvals": ["QA", "Security"],
            "missing_approvals": ["Security"],
            "rollout_allowed": False,
        },
    },
    "M05": dict.fromkeys(
        ("T04", "T08"),
        {"rollout_at": "2030-06-18T14:00:00Z", "notice_by": "2030-06-17T14:00:00Z"},
    ),
    "M06": dict.fromkeys(("T05", "T08"), {"canary_percent": 10}),
    "M07": {"T06": {"action": "hold", "rollback_owner": None}, "T07": {}},
}


@dataclass(frozen=True)
class Case:
    task_id: str
    condition: str
    notes: dict[str, str]
    prompt: str
    expected: dict
    substitute_expected: dict | None = None


def parse_expected(cell: str) -> dict:
    fields = {}
    for entry in cell.split("; "):
        field, value = entry.split(" = ", 1)
        if value.startswith("[") and value.endswith("]"):
            fields[field] = value[1:-1].split(", ") if value[1:-1] else []
            continue
        try:
            fields[field] = json.loads(value)
        except json.JSONDecodeError:
            fields[field] = value
    return fields


def build_cases(source: str, *, pilot: bool) -> list[Case]:
    notes = {}
    tasks = {}
    replacements = {}
    instructions = ""
    for line in source.splitlines():
        if line.startswith("> You are coordinating"):
            instructions = line.removeprefix("> ")
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == 3 and cells[0].startswith("M") and cells[0][1:].isdigit():
            notes[cells[0]] = cells[2]
        elif len(cells) == 3 and cells[0].startswith("T") and cells[0][1:].isdigit():
            tasks[cells[0]] = cells[1], parse_expected(cells[2])
        elif len(cells) == 4 and cells[0] in REPLACEMENT_CHECKS:
            replacements[cells[0]] = cells[1]
    if (
        not instructions
        or len(notes) != 12
        or len(tasks) != 8
        or replacements.keys() != REPLACEMENT_CHECKS.keys()
    ):
        raise ValueError("The scenario is missing instructions, notes, tasks, or replacements.")

    cases = []
    for task_id, (task, expected) in tasks.items():
        if pilot and task_id not in PILOT:
            continue
        prompt = f"{instructions}\n\nTask: {task}"
        cases.append(Case(task_id, "full", notes, prompt, expected))
        for note_id in [PILOT[task_id]] if pilot else notes:
            remaining = {key: value for key, value in notes.items() if key != note_id}
            cases.append(Case(task_id, f"remove:{note_id}", remaining, prompt, expected))
        for note_id, substitute in replacements.items():
            checks = REPLACEMENT_CHECKS[note_id]
            if task_id in checks:
                cases.append(
                    Case(
                        task_id,
                        f"replace:{note_id}",
                        notes | {note_id: substitute},
                        prompt,
                        expected,
                        expected | checks[task_id],
                    )
                )
    return cases


def staging_boundary_cases(cases: list[Case]) -> list[Case]:
    expected_before = next(case.expected for case in cases if case.task_id == "T01")
    selected = [
        case for case in cases if case.task_id == "T02" and case.condition in ("full", "remove:M03")
    ]
    return [
        replace(
            case,
            task_id=task_id,
            prompt=case.prompt.replace("18:00 UTC", time),
            expected=expected_before if task_id == "T02-before" else case.expected,
        )
        for task_id, time in (("T02-before", "17:59 UTC"), ("T02-after", "18:01 UTC"))
        for case in selected
    ]


def same_value(actual, expected) -> bool:
    if expected is None or isinstance(expected, bool):
        return actual is expected
    if isinstance(expected, int):
        return type(actual) in (int, float) and actual == expected
    if isinstance(expected, list):
        return (
            isinstance(actual, list)
            and all(isinstance(item, str) for item in actual)
            and sorted(item.strip().casefold() for item in actual)
            == sorted(item.casefold() for item in expected)
        )
    if not isinstance(actual, str):
        return False
    if expected.endswith("Z"):
        try:
            return datetime.fromisoformat(actual.strip()) == datetime.fromisoformat(expected)
        except ValueError:
            return False
    return actual.strip().casefold() == expected.casefold()


def score(raw: str, expected: dict) -> dict:
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = None
    valid = isinstance(result, dict)
    fields = {
        key: valid and key in result and same_value(result[key], value)
        for key, value in expected.items()
    }
    return {
        "parse_status": "valid" if valid else "malformed",
        "fields": fields,
        "score": sum(fields.values()) / len(fields),
        "all_correct": all(fields.values()),
    }


def run_case(client: OpenAI, case: Case, repeat: int, model: str, limit: int) -> dict:
    notes = "\n".join(f"{key}: {value}" for key, value in case.notes.items())
    prompt = f"{case.prompt}\n\nHistorical notes:\n{notes}"
    record = {
        "task": case.task_id,
        "condition": case.condition,
        "repeat": repeat,
        "ordered_notes": list(case.notes.items()),
        "input": prompt,
        "expected": case.expected,
        "substitute_expected": case.substitute_expected,
        "requested_model": model,
        "max_output_tokens": limit,
        "retry_count": 0,
    }
    start = perf_counter()
    try:
        response = client.responses.create(
            model=model,
            input=prompt,
            text={"format": {"type": "json_object"}},
            max_output_tokens=limit,
            store=False,
        )
    except OpenAIError as error:
        record.update(
            status="blocked",
            error_type=type(error).__name__,
            http_status=getattr(error, "status_code", None),
        )
    else:
        record.update(
            status="scored" if response.status == "completed" else "blocked",
            response_status=response.status,
            model=response.model,
            response_id=response.id,
            raw_response=response.output_text,
            usage=response.usage.model_dump() if response.usage else None,
        )
        if response.status == "completed":
            record["operational"] = score(response.output_text, case.expected)
            if case.substitute_expected is not None:
                record["substitute"] = score(response.output_text, case.substitute_expected)
    record["latency_seconds"] = perf_counter() - start
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", type=Path, default=DEFAULT_SPEC)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--full", action="store_true", help="Include every planned condition.")
    scope.add_argument(
        "--staging-boundary", action="store_true", help="Probe the staging rule expiry."
    )
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--model", default=SNAPSHOT)
    parser.add_argument("--output", type=Path, help="Required for live runs.")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    if args.live and args.output is None:
        parser.error("--live requires --output")

    cases = build_cases(
        args.scenario.read_text(encoding="utf-8-sig"),
        pilot=not (args.full or args.staging_boundary),
    )
    if args.staging_boundary:
        cases = staging_boundary_cases(cases)
    print(f"{len(cases) * args.repeats} planned requests", flush=True)
    if not args.live:
        return

    settings = Settings()
    key = settings.api_key.get_secret_value().strip()
    if not key:
        parser.error("Add OPENAI_API_KEY to .env for the live pilot.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    with (
        args.output.open("x", encoding="utf-8") as stream,
        OpenAI(api_key=key, timeout=settings.model_timeout_seconds, max_retries=0) as client,
    ):
        for repeat in range(1, args.repeats + 1):
            for case in rng.sample(cases, len(cases)):
                record = run_case(client, case, repeat, args.model, settings.max_output_tokens)
                record["order_seed"] = args.seed
                record["recorded_at"] = datetime.now(UTC).isoformat()
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                stream.flush()
                print(f"{repeat} {case.task_id} {case.condition}: {record['status']}", flush=True)
                if record.get("http_status") in (401, 403) or record.get("error_type") == (
                    "APIConnectionError"
                ):
                    parser.exit(1, "Stopped after saving the provider access failure.\n")


if __name__ == "__main__":
    main()
