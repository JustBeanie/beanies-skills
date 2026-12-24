---
name: write-a-readme
description: "Write or repair a README or a changelog so a stranger can decide, install and use the project. Use when a repository has no README, a stale one, or needs release notes from its history."
---

# Write a README

Done when someone with a clean machine gets a first result by following it and nothing else.

## README

1. **Try the project first.** Install it as a stranger would and write down every step you needed. Those are the instructions.
2. **Answer in this order**, and stop when the reader can act:
   1. What it is, in one sentence without adjectives.
   2. Who should use it, and who shouldn't.
   3. The shortest path to one real result, with the output it prints.
   4. Everyday use, as commands to copy.
   5. Settings, in a table: name, default, effect.
   6. What it can't do yet, and known problems.
   7. License, and where to get help.
3. **Show it** if it can be seen: one screenshot or recording near the top, with alt text.
4. **Run every command and open every link** before you finish. Remove badges that tell the reader nothing.

Move anything long into `docs/`. Never describe a planned feature as if it exists.

## Changelog

1. Read the merged changes since the last release, not only their titles: `git log --merges --first-parent <last-tag>..HEAD`.
2. Keep what a user would notice. Drop refactoring, tests and version bumps.
3. Group by what it asks of the reader: **do something** (breaking changes, with the exact step), then **new**, then **fixed**.
4. Describe the effect, not the code: "Large files no longer stop the upload", not "Refactor chunk handler".
5. Link each entry to its change. Don't rewrite entries of earlier releases.
