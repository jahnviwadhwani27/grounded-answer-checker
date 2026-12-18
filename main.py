import argparse
from pathlib import Path
import sys
from checker import check_answer


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Check whether answer claims are grounded in a reference.")
    parser.add_argument("--reference", help="Path to plain-text reference policy")
    parser.add_argument("--answer", help="Path to plain-text AI answer")
    args = parser.parse_args()
    try:
        if args.reference and args.answer:
            reference = Path(args.reference).read_text(encoding="utf-8-sig")
            answer = Path(args.answer).read_text(encoding="utf-8-sig")
        elif not args.reference and not args.answer:
            print("Paste reference text; finish with a line containing END:")
            reference = _read_until_end()
            print("Paste answer text; finish with a line containing END:")
            answer = _read_until_end()
        else:
            parser.error("--reference and --answer must be provided together")
        result = check_answer(reference, answer)
    except OSError as exc:
        parser.error(str(exc))
    print(f"Overall verdict: {result['overall_verdict']}\n")
    for index, claim in enumerate(result["claims"], 1):
        print(f"{index}. {claim['claim']}\n   {claim['verdict']} (similarity: {claim['score']:.3f})\n   {claim['explanation']}")


def _read_until_end():
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            return "\n".join(lines)
        lines.append(line)


if __name__ == "__main__":
    main()
