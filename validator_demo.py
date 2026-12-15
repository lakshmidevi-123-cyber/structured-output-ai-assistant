"""Exercise both accepted and rejected JSON outputs."""
import json
from assistant import ValidationError, validate_record

CASES = [
    ("valid", '{"category":"laboratory","reply":"Check the lab handbook."}', True),
    ("invalid category", '{"category":"transport","reply":"Ask the desk."}', False),
    ("empty reply", '{"category":"fees","reply":"   "}', False),
    ("malformed JSON", '{"category":"fees",', False),
    ("missing field", '{"category":"academics"}', False),
]

if __name__ == "__main__":
    outcomes = []
    for name, raw, should_pass in CASES:
        try:
            result = validate_record(raw)
            actual_pass = True
            detail = json.dumps(result)
        except ValidationError as exc:
            actual_pass = False
            detail = str(exc)
        outcomes.append(actual_pass == should_pass)
        print(f"{name}: {'ACCEPTED' if actual_pass else 'REJECTED'}; expected {'accept' if should_pass else 'reject'} — {detail}")
    print(f"Validator demo: {sum(outcomes)}/{len(outcomes)} expected outcomes observed")
