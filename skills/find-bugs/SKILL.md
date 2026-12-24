---
name: find-bugs
description: "Search existing code for real bugs in repeated passes, prove each one, and fix it. Use when asked to find bugs, audit a module or check that code is solid. Not for reviewing one diff, and not for a bug whose symptom is already known."
---

# Find bugs

Done when a whole pass over the agreed area finds nothing new that is real.

1. **Agree on the area and the tests.** Run the tests first and write down what already fails, so old failures aren't blamed on your fixes.
2. **Learn what the code promises.** Read the callers, the docs and the tests. A bug is a broken promise, so you need the promises first.
3. **Make a pass with one question at a time.** Mixed questions make shallow passes. Good ones:
   - What happens with nothing, one, many, and too many?
   - What happens when this call fails, times out or runs twice?
   - Who else changes this value between the check and the use?
   - What does this ignore: an error, a return value, an exit code, a cut-off list?
   - Which input comes from outside, and what does it reach?
   - Do the comment, the name and the code say the same thing?
4. **Prove each finding** with a failing test, or a command that shows the wrong result. If you can't, call it a suspicion and keep it on a separate list. Never fix a suspicion.
5. **Fix the cause**, one bug per commit, with its test.
6. **Look for its relatives.** Search the codebase for the same mistake. People copy patterns, and so do bugs.
7. **Pass again** over what you changed and what calls it, since fixes bring bugs of their own. Stop after a pass with nothing new.

Report the bugs you fixed, the suspicions, and what you did not look at. "I found nothing in X" is only useful next to "and I didn't read Y".
