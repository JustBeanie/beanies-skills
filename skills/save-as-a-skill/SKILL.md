---
name: save-as-a-skill
description: "Turn work that keeps coming back into a skill for this collection. Use when asked to save, capture or reuse a way of working, or to add a skill to Beanie's Skills. Not for facts about one project, which belong in its docs or memory."
---

# Save as a skill

Done when a fresh session, given only the skill, does the job the way you wanted.

1. **Ask what would be lost without it.** A skill has to change what the agent does. Skip it when the agent already does this well. When the steps never vary, write a script or a check instead: code can't forget a step.
2. **Collect the evidence**: where it went wrong, what the person corrected, which step was surprising. One real correction is worth more than ten sensible rules.
3. **Check the source.** Write it from your own experience, in your own words. Don't copy or paraphrase someone else's skill. For an openly licensed one, use the original and keep its license. For a paid one, take nothing beyond the topic.
4. **Write the description last and most carefully.** It alone decides when the skill is opened. Say what it does, "Use when" with the words people really use, and "Not for" where a neighbor fits better.
5. **Write the steps**:
   - Start with "Done when".
   - Give the reason with a rule that isn't obvious, so it can be bent sensibly.
   - Leave out what any good agent knows, and all praise and drama.
   - One page. Put long reference material in a file next to it.
   - No secrets, private addresses or personal paths.
6. **Try it** in a fresh session on a real task, and on a neighboring task where it should stay closed. Fix the skill, not the test.
7. **Add it**: put it in `skills/<name>/`, list it in `docs/catalog.json`, run `python check.py` and the tests, and open a pull request.
