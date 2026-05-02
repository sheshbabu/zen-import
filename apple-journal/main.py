import os
import re
import sys

from bs4 import BeautifulSoup


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input_dir> <output_dir>")
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    entries_dir = os.path.join(input_dir, "Entries")

    if not os.path.isdir(entries_dir):
        print(f"Error: no Entries/ subdirectory found in {input_dir}")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    html_files = sorted(f for f in os.listdir(entries_dir) if f.endswith(".html"))
    seen = set()

    for filename in html_files:
        path = os.path.join(entries_dir, filename)
        with open(path, encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")

        date, title = parse_filename(filename)
        body = parse_body(soup)

        out_filename = unique_filename(date, title, seen)
        out_path = os.path.join(output_dir, out_filename)

        created = f"{date}T00:00:00Z"
        frontmatter = f"---\ntitle: {title or date}\ncreated: {created}\nupdated: {created}\ntags: Journal\n---\n\n"

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(frontmatter + body)
        print(f"  {out_filename}")

    print(f"\nDone: {len(html_files)} notes written to {output_dir}")


def parse_filename(filename):
    # "2024-11-01_My_Title.html" -> ("2024-11-01", "My Title")
    # "2024-04-27.html"         -> ("2024-04-27", "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:_(.+))?\.html$", filename)
    date = m.group(1)
    raw_title = m.group(2) or ""
    # strip Apple's duplicate-entry suffix e.g. "(1)"
    raw_title = re.sub(r"^\(\d+\)$", "", raw_title).strip()
    title = raw_title.replace("_", " ")
    return date, title


def parse_body(soup):
    # Body content is p.p2 (text) and p.p3 (blank lines) — siblings in <body>,
    # between the opening and closing p.p1 markers.
    p1s = soup.body.find_all("p", class_="p1")
    if len(p1s) < 2:
        return ""

    lines = []
    for el in p1s[0].next_siblings:
        if not hasattr(el, "name") or el.name != "p":
            continue
        cls = el.get("class", [])
        if "p1" in cls:
            break
        if "p3" in cls:
            lines.append("")
        elif "p2" in cls:
            lines.append(el.get_text(" ", strip=True))

    # strip leading/trailing blank lines and collapse runs of 2+ blanks
    body = "\n".join(lines).strip()
    body = re.sub(r"\n{3,}", "\n\n", body)
    return body


def unique_filename(date, title, seen):
    base = f"{date} {title}".strip() if title else date
    base = re.sub(r"[^\w\s\-]", "", base).strip()
    base = re.sub(r"\s+", " ", base)[:80]
    candidate = base
    n = 1
    while candidate in seen:
        n += 1
        candidate = f"{base} ({n})"
    seen.add(candidate)
    return candidate + ".md"


if __name__ == "__main__":
    main()
