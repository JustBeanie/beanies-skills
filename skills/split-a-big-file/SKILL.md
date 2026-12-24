---
name: split-a-big-file
description: "Split an oversized source file or class into smaller ones without changing what it does. Use when a file is too long to follow, or when asked to break up or modularize one."
---

# Split a big file

Done when every caller works unchanged, the tests pass, and no new file needs another one's insides.

1. **Check that it needs splitting.** Length alone is a weak reason. Good ones: unrelated reasons to edit it, constant merge conflicts, or parts nobody can test alone.
2. **Pin the behavior.** Run the tests. If the file has few, add some that record what it does today, bugs included.
3. **Map it.** List each function with what it calls, what shared state it touches and who uses it from outside. Group them by what they know about, not by kind: "billing rules", not "helpers".
4. **Order the groups.** Start with one that nothing else in the file depends on, or one that depends on nothing. If two groups each need the other, find the piece they share and move that first.
5. **Move one group at a time, without editing it.** Keep the old names available from the old place, so no caller changes yet. Run the tests, then commit. A reviewer can check a pure move at a glance, but not a move with improvements mixed in.
6. **Move the callers over** to the new places in their own commit, then remove the old names. Leave them if other projects use them.
7. **Improve things last, or not at all.** Found a bug on the way? Write it down and fix it separately.

Look out for code that runs on import, module-level state that now exists twice, import cycles, private names that tests patch, and lists of files in the build or the packaging.

Stop when each file has one topic. Twenty tiny files are as hard to follow as one huge one.
