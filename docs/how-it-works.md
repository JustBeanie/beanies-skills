---
title: How skills work
description: What a skill is, when an agent opens it, and what these ones have in common
template: skill.html
---

# How skills work

<p class="lead">A skill is a short page of instructions. Your agent keeps the description in mind and reads the rest only when it needs it.</p>

## From request to result

1. **The agent sees the descriptions.** At the start of a session it gets the name and description of every skill you have, and nothing more.
2. **You ask for something.** If a description fits, the agent opens that skill and reads the whole page.
3. **It follows the steps**, and runs the skill's script if there is one.
4. **It checks the "Done when" line** before it calls the job finished.

An unused skill costs you only its description. That is why each one says what it does, when to use it, and often what it is *not* for.

## What is in one

```text
tidy-a-repo/
├── SKILL.md          the description and the steps
└── scripts/
    └── report.py     only if the steps need one
```

The top of `SKILL.md` holds the description, which decides when the skill is opened:

```yaml
name: write-plainly
description: "Rewrite prose so it reads like a person wrote it ... Use when text sounds generated ... Not for code ..."
```

This is the open [Agent Skills format](https://agentskills.io/), so the same folder can work in more than one agent.

## When the wrong skill opens

Agents choose from the descriptions, and sometimes they miss.

- **Nothing opened?** Name the skill: "use find-bugs on this folder". In Claude Code you can type `/find-bugs`.
- **The wrong one opened?** Say so, and name the one you want.
- **It keeps happening?** The description probably needs work. [Open an issue](https://github.com/JustBeanie/beanies-skills/issues) with the request you typed.

## What the checks cover

Every change is checked for the format, for broken links, and for secrets or private details. The checks can't tell whether a skill gives good advice. Read a skill before you trust it with your work. Each one fits on about a page, and this site shows the full text.
