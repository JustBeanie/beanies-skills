---
name: make-it-faster
description: "Make slow code, tests, builds or pages faster by measuring first and proving the gain. Use when something is slow, costs too much CPU or memory, or when asked to optimize."
---

# Make it faster

Done when a repeated measurement shows the goal was met and the output is the same as before.

1. **Agree on the number**: which action, on which input, and how fast is fast enough. Use input of the real size.
2. **Measure five times** and keep the middle value and the spread. A change smaller than the spread proves nothing. Quiet the machine first, and say if the caches were warm.
3. **Save the output** for a few inputs, so you can compare it later.
4. **Profile. Don't guess.** Find where the time goes: waiting (network, disk, locks) or working (CPU). They need different fixes. For a build or a test run, get the time of each step.
5. **Take the largest piece** and try, in this order:
   1. Don't do it: work nobody uses, or done twice.
   2. Do it once: move it out of the loop, batch the requests, keep the result.
   3. Do it with a better method or data structure.
   4. Do independent parts at the same time.
   5. Only then tune the code itself.
6. **Change one thing, then measure and compare the output.** Keep it only if it beats the spread. Otherwise undo it, even if it is clever.
7. **Repeat from step 4**, because the slowest part has moved. Stop at the goal.

Report before, after, the input and the machine. For every cache you add, say when its content goes out of date. Never win time by skipping a check without saying so.
