---
name: map-a-codebase
description: "Learn an unfamiliar codebase quickly and write a short map of it. Use when new to a repository, returning after a long time, or asked how a project works or where something happens."
---

# Map a codebase

Done when the map says where to go for each common change, and every claim in it was checked in the code.

1. **Read what it says about itself**: README, agent instructions, the manifest, the CI files. CI shows how it is really built and tested. Note where the docs and the code disagree.
2. **Find the doors**: the commands, routes, jobs, event handlers and exports by which anything gets in.
3. **Follow one real request** from a door to the result and back. Write down each file and the hand-over between them. This teaches more than listing every folder.
4. **Find the state**: databases, files, queues, caches, and which code may change each one.
5. **Ask the history.** The files changed most often in the last months are where the work happens. Files that always change together are connected, whatever the folders say.

   ```sh
   git log --since="6 months ago" --format= --name-only | sort | uniq -c | sort -rn | head -20
   ```

6. **Build it and run its tests.** Write down the exact commands that worked.
7. **Write the map**, one page at most:
   - what it does, in two sentences;
   - the path from step 3;
   - a table from "I want to change..." to the file;
   - the commands;
   - the traps: things that look one way and work another.

Link to files by path. Mark anything you inferred but did not check. Leave out what a folder listing already shows.
