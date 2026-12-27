---
name: 10xspeed
description: "Look for a tenfold speedup in a codebase by questioning its design, and measure every idea. Use when asked for 10x, a huge or radical speedup, or when ordinary tuning has run out. Not for one known slow spot or a modest goal, which make-it-faster handles."
---

# 10x speed

Done when a design at least ten times faster is measured and gives the same results, or when the measurements show what stands in the way of one.

Start as if a very good engineer had read this code and seen a tenfold gain that nobody else has found. That is a reason to search hard, not proof that the gain exists.

1. **Set the baseline first.** Pick the real workload, at real size, and the number that matters: time, throughput, memory or cost. Run it at least five times and write down the middle value, the spread, the machine and the command. If the numbers drift between runs, take turns: old, new, old, new. Save the outputs, and check that the tests pass before you touch anything.
2. **Find the floor.** Profile, then work out how little the job really needs: bytes to read, items to touch, round trips to make. The gap between that floor and the baseline shows whether 10x is there and where. If a part takes 20% of the time, removing it whole gives 1.25x, so look for what makes the big parts necessary.
3. **Look for yourself.** Treat every comment, old issue or design note that says it must be this way as a claim to test. List the assumptions the design rests on, and ask of each what would be possible if it were false. For example:
   - all of the work has to happen, now, on every request, or in this process
   - the data has to have this shape, live in this place, or be exact
   - the steps have to run in this order, or one item at a time
   - this library, language, protocol or database has to do it
4. **Write down at least five different ideas**, with some you'd normally dismiss. Different means another design, not another setting. Estimate the gain of each from the profile, and note what would prove it wrong.
5. **Test the most promising ones cheaply.** Build the smallest version that can fail, on a branch of its own, and run it against the baseline workload. Record every result, also the bad ones. Try ideas together too, since gains can multiply or cancel out.
6. **Don't settle for the first small win.** At 1.3x, note it and go back to step 3 with the new profile. Stop when you reach 10x and have tried the promising ideas, when you are close to the floor, or when the ideas left need a decision that isn't yours.
7. **Build the winner properly.** If several pass, take the simplest one that also holds up as the input grows. Compare its outputs with the saved ones, run all the tests, and feed random inputs to the old and new versions when the tests are thin. Try the edge cases the old design handled quietly: empty input, errors, order, two users at once, restarts. Dropping a feature, a check or a guarantee is not a speedup. If an idea needs that, offer it as a choice and leave it out of the result.

Report a table with every idea tried: before, after, spread, factor, and kept or dropped with the reason. Give only numbers you measured, and mark an estimate as one. Say what the winner costs in memory, complexity or stale data. If the honest answer is 3x, say 3x and show what blocks the rest.
