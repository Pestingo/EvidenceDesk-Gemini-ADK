from argparse import ArgumentParser
from pathlib import Path
import json
from audit_core import audit, DEMO

def main():
    p = ArgumentParser(description="Offline claim audit; no API, model, or credentials")
    p.add_argument("--claim", action="append", help="field=value, repeat for multiple claims")
    p.add_argument("--json", type=Path, help="Save complete evidence and trace")
    args = p.parse_args()
    try:
        result = audit("\n".join(args.claim) if args.claim else DEMO)
    except ValueError as exc:
        p.error(str(exc))
    print("LOCAL SIMULATION — fictional source records\n")
    for f in result["findings"]:
        print(f"{f['field']} = {f['claimed']} | {f['status'].upper()}")
    print("\n"+result["revised"])
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, indent=2), encoding="utf-8")
if __name__ == "__main__":
    main()
