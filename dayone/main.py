import json
import re
import os
import sys


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input.json> <output_dir>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_dir = sys.argv[2]

    os.makedirs(output_dir, exist_ok=True)

    with open(input_file) as f:
        data = json.load(f)

    version = data.get("metadata", {}).get("version")
    if version != "1.0":
        print(f"Error: unsupported Day One export version: {version}")
        sys.exit(1)

    entries = data["entries"]
    seen = {}

    for entry in entries:
        title, content = convert(entry)
        filename = safe_filename(title)

        if filename in seen:
            seen[filename] += 1
            base = filename[:-3]
            filename = f"{base} ({seen[filename]}).md"
            seen[filename] = 1
        else:
            seen[filename] = 1

        out_path = os.path.join(output_dir, filename)
        with open(out_path, "w") as f:
            f.write(content)
        print(f"  {filename}")

    print(f"\nDone: {len(entries)} notes written to {output_dir}")


def convert(entry):
    raw_text = entry.get("text", "")
    text = unescape_markdown(raw_text)
    title, body = extract_title_and_body(text)

    if not title:
        title = entry["creationDate"][:10]

    created = entry["creationDate"]
    updated = entry["modifiedDate"]
    tags = ["Journal"]
    tags_str = ", ".join(tags)
    frontmatter = f"---\ntitle: {title}\ncreated: {created}\nupdated: {updated}\ntags: {tags_str}\n---\n\n"
    return title, frontmatter + body


def unescape_markdown(text):
    return re.sub(r"\\([^\w\s])", r"\1", text)


def extract_title_and_body(text):
    lines = text.split("\n")
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        body = "\n".join(lines[1:]).lstrip("\n")
        return title, body
    return None, text


def safe_filename(title):
    name = re.sub(r"[^\w\s\-]", "", title).strip()
    name = re.sub(r"\s+", " ", name)
    return name[:80] + ".md"


if __name__ == "__main__":
    main()
