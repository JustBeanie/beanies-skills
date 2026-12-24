---
name: tidy-a-repo
description: "Review and clean up leftover Git branches, worktrees, stashes and committed junk without losing work. Use when a repository has piled-up branches or worktrees, or when asked to clean up a repo."
---

# Tidy a repo

Done when everything left has a reason to be there, and nothing was removed that exists nowhere else.

1. **Get the facts.** The report changes nothing and doesn't contact the remote:

   ```sh
   git fetch --prune
   python <this skill's folder>/scripts/report.py [REPO]
   ```

2. **Sort each item:**

   | The report says | Usually |
   |---|---|
   | merged, clean | safe to remove |
   | same changes as the base | safe: it was squashed or rebased in |
   | own commits, on a remote | the local copy is safe to remove, the remote one is not yours to judge |
   | own commits, only here | keep, and ask |
   | uncommitted changes | keep, and ask. Look at them first |
   | in use by another worktree | leave it; a session may be running there |

3. **Show the list and ask** before removing anything that isn't merged, any stash, and anything on a remote. One question for the whole list is enough.
4. **Leave a way back.** Write down the commit of everything you remove: `git branch <name> <commit>` brings it back while Git still has the commit, usually for some weeks.
5. **Remove with the careful commands**: `git worktree remove` and `git branch -d`. When Git refuses, find out why. `--force` and `-D` are answers to an explicit yes, not to an error message. A squashed branch does need `-D`, so check the report first.
6. **Committed junk** (build output, logs, editor folders): `git rm --cached` it and add it to `.gitignore`, in its own pull request. A committed secret is different: it has leaked. Tell the owner to replace it; deleting the file doesn't help.

Never rewrite shared history to tidy up. Don't touch branches that other people or agents may be using.
