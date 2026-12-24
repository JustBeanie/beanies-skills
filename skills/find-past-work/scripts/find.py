# SPDX-License-Identifier: MIT
"""Search this computer's Claude Code and Codex session logs. Reads only; sends nothing anywhere.

    python find.py WORD [WORD...] [--days N] [--who user|assistant] [--limit N]

A message matches when it has every word, in any case. The newest messages come first.
"""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)"
    r"|\b(?:gh[pousr]_|github_pat_|glpat-|sk-|xox[abprs]-|AKIA|AIza|eyJ)[\w.-]{12,}"
    r"|(?i:(?:password|passwd|secret|token|api[_-]?key|authorization)[\"']?\s*[:=]\s*(?:bearer\s+)?[\"']?)[^\s\"',;]{8,}"
    r"|(?<=://)[^\s/:@]+:[^\s/@]+(?=@)", re.S)


def folders(home=None):
    home = Path(home or Path.home())
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude")
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    return [claude / "projects", codex / "sessions"]


def message(line):
    """(time, who, text) of a log line a person or the assistant wrote, else None."""
    try:
        row = json.loads(line)
    except ValueError:
        return None
    if not isinstance(row, dict):
        return None
    body = row.get("message") if row.get("type") in ("user", "assistant") else row.get("payload")
    if not isinstance(body, dict) or body.get("role") not in ("user", "assistant"):
        return None
    if row.get("isMeta") or row.get("isCompactSummary"):
        return None
    content = body.get("content")
    if isinstance(content, list):  # Tool calls and their results are left out: they repeat whole files.
        content = "\n".join(str(part.get("text") or "") for part in content
                            if isinstance(part, dict) and part.get("type") in ("text", "input_text", "output_text"))
    if not isinstance(content, str) or not content.strip():
        return None
    return str(row.get("timestamp") or ""), body["role"], content


def excerpt(text, words, width=300):
    text = SECRET.sub("[hidden]", text)
    text = " ".join(text.split())
    at = min((i for i in (text.lower().find(word) for word in words) if i >= 0), default=0)
    start = max(0, at - width // 3)
    return ("..." if start else "") + text[start:start + width] + ("..." if start + width < len(text) else "")


def search(words, roots, days=None, who=None, now=None):
    words = [word.lower() for word in words]
    oldest = (now or time.time()) - days * 86400 if days else 0
    # Reading a line as JSON is slow and logs are huge, so first look for the words in the raw line.
    # JSON may write other characters than these differently, so words with them are left to the real check.
    plain = [word.encode() for word in words if re.fullmatch(r"[a-z0-9 _.,:;=+#@!?()\[\]{}-]+", word)]
    found = {}
    for root in roots:
        for path in root.rglob("*.jsonl") if root.is_dir() else ():
            try:
                if path.stat().st_mtime < oldest:
                    continue
                with path.open("rb") as lines:
                    for line in lines:
                        low = line.lower()
                        if not all(word in low for word in plain):
                            continue
                        hit = message(line.decode("utf-8", errors="replace"))
                        if not hit or (who and hit[1] != who):
                            continue
                        if all(word in hit[2].lower() for word in words):
                            # A continued session copies old messages, so each one counts once.
                            found.setdefault(hit, path)
            except OSError as error:
                print(f"could not read {path}: {error}", file=sys.stderr)
    return sorted(((*hit, path) for hit, path in found.items()), key=lambda row: row[0], reverse=True)


def main(argv=None, roots=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("words", nargs="+", metavar="WORD")
    parser.add_argument("--days", type=int, help="only sessions used in the last N days")
    parser.add_argument("--who", choices=("user", "assistant"))
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = search(args.words, roots or folders(), args.days, args.who)
    for when, role, text, path in rows[:args.limit]:
        print(f"{when[:16].replace('T', ' ')}  {role}  {path.stem}\n  {excerpt(text, [w.lower() for w in args.words])}\n")
    print(f"{len(rows)} messages" + (f", the newest {args.limit} shown" if len(rows) > args.limit else ""))


if __name__ == "__main__":
    main()
