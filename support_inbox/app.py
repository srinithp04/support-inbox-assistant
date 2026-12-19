"""Run the local review pipeline and write its results."""

import argparse
import json
from pathlib import Path

from .data import load_dataset
from .routing import process_email


def render_summary(results: list[dict]) -> str:
    rows = [(item["email_id"], item["intent"], item["priority"],
             f"{item['ticket_reference'] or '-'} ({item['ticket_match']})",
             item["action"], item["review_reason"] or "-") for item in results]
    headings = ("Email", "Intent", "Priority", "Ticket", "Action", "Review reason")
    widths = [max(len(row[column]) for row in [headings, *rows]) for column in range(len(headings))]
    def format_row(row: tuple) -> str:
        return " | ".join(value.ljust(width) for value, width in zip(row, widths))
    return "\n".join([format_row(headings), "-+-".join("-" * w for w in widths),
                      *(format_row(row) for row in rows)])


def run(input_path: Path, output_dir: Path) -> list[dict]:
    emails, tickets = load_dataset(input_path)
    results = [process_email(email, tickets) for email in emails]
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output_dir / "summary.txt").write_text(render_summary(results) + "\n", encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Review support emails locally")
    parser.add_argument("--input", type=Path, default=Path("examples/synthetic-inbox.json"))
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args()
    results = run(args.input, args.output)
    print(render_summary(results))
    print(f"\nProcessed {len(results)} emails. Results saved to {args.output}.")


if __name__ == "__main__":
    main()
