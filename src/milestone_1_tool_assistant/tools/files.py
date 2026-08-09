"""File tool for the Milestone 1 tool assistant.

Just reads a text document from disk and returns its contents — that's it.
The model does the parsing (numbers, totals, etc.), which keeps this tool
trivial and lets the three-tool demo chain come together naturally:

    read_data(doc/example1.txt) -> full text of the reimbursement form
    calculator("479924+800000+500000") -> "1779924"
    get_fx_rate(IDR, USD) -> "5.6e-05"
"""

from pathlib import Path
from pydantic import BaseModel


class FileInput(BaseModel):
    path: str


def run(args: dict) -> str:
    try:
        a = FileInput.model_validate(args)
        p = Path(a.path)
        if not p.exists():
            return f"ERROR: file not found: {a.path}"
        # utf-8-sig tolerates a BOM if the file was saved from Notepad/Excel.
        return p.read_text(encoding="utf-8-sig")
    except Exception as e:
        return f"ERROR: {e}"
