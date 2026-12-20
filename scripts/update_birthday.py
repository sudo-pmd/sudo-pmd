from datetime import date, datetime, timezone
from pathlib import Path
import re

BIRTH_MONTH = 8
BIRTH_DAY = 29

README_PATH = Path("README.md")
START_MARKER = "<!-- BIRTHDAY:START -->"
END_MARKER = "<!-- BIRTHDAY:END -->"


def safe_birthday(year: int, month: int, day: int) -> date:
    """Gère le 29 février lors des années non bissextiles."""
    try:
        return date(year, month, day)
    except ValueError:
        return date(year, 2, 28)


def generate_birthday_block() -> str:
    today = datetime.now(timezone.utc).date()
    this_year_bday = safe_birthday(today.year, BIRTH_MONTH, BIRTH_DAY)

    if this_year_bday == today:
        days_left = 0
        progress = 100.0
    elif this_year_bday > today:
        next_bday = this_year_bday
        prev_bday = safe_birthday(today.year - 1, BIRTH_MONTH, BIRTH_DAY)
        days_left = (next_bday - today).days
        progress = ((today - prev_bday).days / (next_bday - prev_bday).days) * 100
    else:
        next_bday = safe_birthday(today.year + 1, BIRTH_MONTH, BIRTH_DAY)
        prev_bday = this_year_bday
        days_left = (next_bday - today).days
        progress = ((today - prev_bday).days / (next_bday - prev_bday).days) * 100

    if days_left == 0:
        line = "Happy birthday — new cycle unlocked."
    else:
        unit = "day" if days_left == 1 else "days"
        line = f"Next birthday in {days_left} {unit} &bull; {progress:.1f}% of the cycle completed"

    return (
        f"{START_MARKER}\n"
        f'<div align="center">\n'
        f"  <sub>{line}</sub>\n"
        f"</div>\n"
        f"{END_MARKER}"
    )


def main() -> None:
    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )

    if not pattern.search(content):
        raise ValueError("Balises BIRTHDAY:START / BIRTHDAY:END introuvables dans README.md.")

    updated_content = pattern.sub(generate_birthday_block(), content, count=1)
    README_PATH.write_text(updated_content, encoding="utf-8")


if __name__ == "__main__":
    main()
