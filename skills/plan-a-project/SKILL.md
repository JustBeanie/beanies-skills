---
name: plan-a-project
description: "Turn a project idea into a written plan and an ordered list of tasks before any code. Use when starting something new or large, or when asked for a plan, a spec or a task breakdown. Not for a change that fits in one sitting."
---

# Plan a project

Done when someone who was not in the conversation could build the first task without asking a question.

1. **Write the goal in one sentence**, from the side of the person who will use it. Then write what is out of scope. If you can't name anything out of scope, the goal is still too vague.
2. **Look before you invent.** Read the existing code, its conventions and its open issues. Search for a finished tool that already does the job, and say why you are or aren't using it.
3. **List what you don't know.** Settle what you can by reading or by a small experiment. Ask the person only about choices that are theirs: money, looks, names, risk. Ask them together, each with a recommendation.
4. **Walk through one real use**, step by step, with real values. Where does the data come from, where is it kept, what happens when a step fails? Most missing pieces show up here.
5. **Choose the riskiest assumption** and make testing it the first task.
6. **Cut the work into tasks.** Each one leaves the project working, can be checked on its own, and names:
   - what changes, and the files if you know them;
   - how to tell that it is done, as a command or something a person can see;
   - which tasks must come first, and why. "It feels natural" is not a dependency.
7. **Read the plan as a critic.** Which task can't be checked? Which two edit the same file at once? What did step 4 need that no task builds? Fix the plan, then stop: a second pass finds much, a fifth finds little.

Keep the plan in the repository, next to the code. When the work proves the plan wrong, change the plan in the same commit.
