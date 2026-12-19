# Support Inbox Assistant

A local Python 3.12 application that reviews a fictional support inbox. It matches ticket references, assigns intent and priority, and produces factual drafts or human-review reasons. It sends no email and calls no external services.

## Windows setup

Install Python 3.12 and set `$Python` to its executable. If Python 3.12 is on PATH, use `python`. For the workspace-local runtime used during development, use the path below.

```powershell
$Python = ".\.runtime\python\tools\python.exe"
& $Python -m venv .venv
.\.venv\Scripts\python.exe -m pip install "pytest>=8,<9"
```

For a fresh clone without the local runtime, set `$Python = "python"` or use the full path to your installed Python 3.12 executable before running the remaining commands.

## Run and test

```powershell
.\.venv\Scripts\python.exe -m support_inbox.app
.\.venv\Scripts\python.exe -m pytest
```

The default input is `examples/synthetic-inbox.json`, a fictional sample. Results are written to `output/results.json` and `output/summary.txt`. Use `--input` and `--output` to select other paths. The application uses only the standard library.

## Structure

- `support_inbox/data.py` validates records and indexes tickets.
- `support_inbox/routing.py` matches references, applies ordered classification rules and drafts replies from recorded ticket fields.
- `support_inbox/privacy.py` redacts common identity and phone formats.
- `support_inbox/app.py` runs the pipeline and writes local results.
- `tests/` exercises matching, routing, redaction and output using the fictional sample.

## Limitations

Ticket records are snapshots. A scheduled slot does not establish live technician availability. A human must verify customer ownership and each draft before sending. The application cannot process refunds, cancel visits or send messages. Rules may miss unfamiliar wording, and redaction may miss other personal information. Keep real inbox data and generated review files local.
