# SPDX-License-Identifier: MIT
"""Check every skill's format and links, and search every file here for secrets and private details.

    python check.py            check; exit 1 on a problem
    python check.py --list     also rewrite the table in README.md

Words of your own that must stay private, such as a home domain, go in private-words.txt, one a line.
Git ignores that file, so only your own computer checks for them.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FRONT = re.compile(r'\A---\nname: (.+)\ndescription: "([^"\\\n]+)"\n---\n\n# .+\n')
START, END = "<!-- skills -->", "<!-- /skills -->"
MAX_DESCRIPTION, MAX_LINES, MAX_BYTES = 1024, 200, 12_000
FORBIDDEN = {
    "a private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    "an access token": r"\b(?:gh[pousr]_\w{20,}|github_pat_\w{20,}|glpat-[\w-]{16,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16})",
    "a private address": r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})\b",
    "a private host name": r"(?i)\b(?:[a-z0-9-]+\.)*[a-z0-9-]+\.(?:lan|internal|home\.arpa)\b",
    "a personal path": r"(?i)\b[a-z]:[\\/]+users[\\/]|(?<![\w.])/(?:home|users)/[a-z0-9]",
}


def check_skill(folder):
    """(description, problems) of one skill."""
    path, problems = folder / "SKILL.md", []
    if not path.is_file():
        return "", ["has no SKILL.md"]
    text = path.read_text(encoding="utf-8")
    head = FRONT.match(text)
    if not head:
        return "", ['must start with name, description in double quotes, and one "# Title"']
    name, description = head.groups()
    if name != folder.name or not NAME.fullmatch(name) or len(name) > 64:
        problems.append(f"name {name!r} must be the folder's name, in lowercase with hyphens")
    if len(description) > MAX_DESCRIPTION:
        problems.append(f"description is over {MAX_DESCRIPTION} characters")
    if "Use when" not in description:
        problems.append('description must say "Use when"')
    if "Done when" not in text:
        problems.append('must say "Done when"')
    if len(text.splitlines()) > MAX_LINES or len(text.encode()) > MAX_BYTES:
        problems.append(f"is over {MAX_LINES} lines or {MAX_BYTES} bytes")
    for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)", text):
        target = (folder / link).resolve()
        if not re.match(r"[a-z]+:", link) and not (target.is_relative_to(folder.resolve()) and target.exists()):
            problems.append(f"link {link} does not lead to a file of the skill")
    for script in re.findall(r"scripts/[\w.-]+", text):
        if not (folder / script).is_file():
            problems.append(f"{script} is missing")
    return description, problems


def leaks(root):
    """Secrets and private details in any file under root. The words themselves are never printed."""
    own = root / "private-words.txt"
    words = own.read_text(encoding="utf-8").split("\n") if own.is_file() else []
    patterns = FORBIDDEN | {f"private word {n}": "(?i)" + re.escape(word.strip())
                            for n, word in enumerate(words, 1) if word.strip()}
    problems = []
    for file in sorted(root.rglob("*")):
        name = file.relative_to(root)
        if file == own or not file.is_file() or {".git", "__pycache__"} & set(name.parts):
            continue
        body = file.read_text(encoding="utf-8", errors="replace")
        problems += [f"{name.as_posix()} has {what}" for what, pattern in patterns.items() if re.search(pattern, body)]
    return problems


def catalog(root):
    """Skills that the docs site's catalog leaves out, or that no longer exist."""
    file = root / "docs" / "catalog.json"
    if not file.is_file():
        return []
    listed = {name for group in json.loads(file.read_text(encoding="utf-8"))["groups"] for name in group["skills"]}
    present = {folder.name for folder in (root / "skills").iterdir() if folder.is_dir()}
    return [f"docs/catalog.json must {'list' if name in present else 'drop'} {name}" for name in sorted(listed ^ present)]


def table(rows):
    lines = ["| Skill | What it does |", "|---|---|"]
    lines += [f"| [{name}](skills/{name}/SKILL.md) | {description.split('. ')[0].rstrip('.')} |"
              for name, description in rows]
    return "\n".join([START, *lines, END])


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    rows, problems = [], []
    for folder in sorted(p for p in (root / "skills").iterdir() if p.is_dir()):
        description, found = check_skill(folder)
        rows.append((folder.name, description))
        problems += [f"{folder.name}: {problem}" for problem in found]
    problems += catalog(root)
    problems += leaks(root)
    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(re.escape(START) + ".*" + re.escape(END), lambda match: table(rows), text, flags=re.S)
    if "--list" in argv and not problems:
        readme.write_text(new, encoding="utf-8", newline="\n")
    elif new != text:
        problems.append("README.md: the table is out of date; run python check.py --list")
    print("\n".join(problems) or f"{len(rows)} skills, all fine")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
