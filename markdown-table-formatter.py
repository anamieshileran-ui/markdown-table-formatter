"""12-markdown-table-formatter.py — Python port of the JavaScript formatter.

Auto-aligning Markdown table prettifier. Accepts headers plus rows (or CSV
text), detects numeric columns, pads every column to a uniform width, and
emits a GitHub-flavoured Markdown table with correct alignment markers.

Run with:  python 20-unique-codes/12-markdown-table-formatter.py
Standard library only (``csv``, ``io``).
"""

import csv
import io


def parse_csv(csv_text: str) -> list[list[str]]:
    """Parse CSV text into rows of strings.

    Uses the standard ``csv`` module, so quoted fields, embedded commas,
    doubled-quote escapes, and CRLF endings are all handled.

    Args:
        csv_text: CSV input.

    Returns:
        Parsed rows (blank trailing lines removed).
    """
    if not isinstance(csv_text, str):
        raise TypeError("csv must be a string")
    rows = [row for row in csv.reader(io.StringIO(csv_text)) if row]
    return rows


def is_numeric(value) -> bool:
    """Decide whether a string is numeric (wholly parses as a finite number).

    Args:
        value: Cell text.

    Returns:
        True if the trimmed text parses wholly as a finite number.
    """
    text = str(value).strip()
    if not text:
        return False
    try:
        float(text)
    except ValueError:
        return False
    return True


def escape_cell(value) -> str:
    """Escape a cell for Markdown: pipes become ``\\|`` and newlines spaces.

    Args:
        value: Raw cell value.

    Returns:
        Escaped cell text.
    """
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def format_markdown_table(headers, rows, align=None) -> str:
    """Format headers + rows as an aligned Markdown table.

    Numeric columns right-align (``---:``); others left-align (``---``)
    unless an explicit per-column alignment is supplied.

    Args:
        headers: Column headers.
        rows: Body rows; ragged rows are padded with empty cells.
        align: Optional per-column ``"left"``/``"right"``/``"center"`` list.

    Returns:
        GitHub-flavoured Markdown table.

    Raises:
        TypeError: If headers is not a non-empty list.
    """
    if not isinstance(headers, (list, tuple)) or len(headers) == 0:
        raise TypeError("headers must be a non-empty list")
    cols = len(headers)
    head = [escape_cell(h) for h in headers]
    body = [
        [escape_cell(row[i]) if i < len(row) else "" for i in range(cols)]
        for row in rows
    ]
    widths = [
        max([3, len(head[c])] + [len(r[c]) for r in body]) for c in range(cols)
    ]
    aligns = []
    for c in range(cols):
        if align and c < len(align) and align[c]:
            aligns.append(align[c])
            continue
        non_empty = [r[c] for r in body if r[c] != ""]
        aligns.append("right" if non_empty and all(is_numeric(v) for v in non_empty) else "left")

    def pad(text: str, c: int) -> str:
        width = widths[c]
        if aligns[c] == "right":
            return text.rjust(width)
        if aligns[c] == "center":
            total = width - len(text)
            left = total // 2
            return " " * left + text + " " * (total - left)
        return text.ljust(width)

    def marker(c: int) -> str:
        width = widths[c]
        if aligns[c] == "right":
            return "-" * (width - 1) + ":"
        if aligns[c] == "center":
            return ":" + "-" * (width - 2) + ":"
        return "-" * width

    lines = [
        "| " + " | ".join(pad(h, c) for c, h in enumerate(head)) + " |",
        "| " + " | ".join(marker(c) for c in range(cols)) + " |",
    ]
    lines.extend(
        "| " + " | ".join(pad(cell, c) for c, cell in enumerate(r)) + " |"
        for r in body
    )
    return "\n".join(lines)


def format_csv_as_markdown(csv_text: str, align=None) -> str:
    """Format a table directly from CSV text (first row = headers).

    Args:
        csv_text: CSV input whose first row is the header row.
        align: Optional per-column alignment overrides.

    Returns:
        Aligned Markdown table.
    """
    rows = parse_csv(csv_text)
    if not rows:
        raise ValueError("CSV contains no rows")
    return format_markdown_table(rows[0], rows[1:], align=align)


def main() -> None:
    """Demo entry point, run when executed as a script."""
    csv_data = "\n".join([
        "Planet,Diameter (km),Moons,Has rings",
        "Mercury,4879,0,No",
        "Venus,12104,0,No",
        "Earth,12742,1,No",
        "Mars,6779,2,No",
        "Jupiter,139820,95,Yes",
        "Saturn,116460,146,Yes",
    ])
    print("=== CSV in ===")
    print(csv_data)
    print("\n=== Markdown out (numeric columns auto right-aligned) ===")
    print(format_csv_as_markdown(csv_data))
    print("\n=== From lists, with a custom centred column ===")
    print(format_markdown_table(
        ["Name", "Score", "Grade"],
        [["Ada Lovelace", 98, "A"], ["Alan Turing", 100, "A"], ["Grace|Hopper", 87, "B"]],
        align=["left", "right", "center"],
    ))


if __name__ == "__main__":
    main()
