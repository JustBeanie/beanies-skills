---
title: Add a skill
description: Turn a way of working into a skill, check it, and suggest it for this collection
template: skill.html
---

# Add a skill

<p class="lead">A good skill comes from work that keeps coming back, and from the moment it went wrong.</p>

## Let the agent write it

Finish the job first. Then, in the same session, ask:

> Save what we just did as a skill.

[Save as a skill](skills/save-as-a-skill.md) takes it from there. It asks what would be lost without the skill, and stops if the answer is nothing.

## Write it by hand

Make `skills/<name>/SKILL.md`, with the folder's name as the skill's name:

```markdown
---
name: water-the-plants
description: "Decide which plants need water today. Use when asked about watering. Not for repotting."
---

# Water the plants

Done when every dry pot has been watered and the wet ones were left alone.

1. **Feel the soil** before you look at the calendar. ...
```

The checks insist on "Use when" in the description and on a "Done when" line.

To give it a page on this site, add it to a group in `docs/catalog.json`, with two example requests and a skill to use next. Then run:

```sh
python check.py --list
python -m unittest discover -s tests
```

## Suggest it here

Open an issue on [GitHub](https://github.com/JustBeanie/beanies-skills/issues) and include the skill or a link to it. The repository there is a mirror, so a pull request can't be merged. If I take yours, I add it to the source by hand and credit you.

Skills here are general and written from scratch. One that fits only a single project belongs in that project's own repository.

## Work on this site

```sh
python -m pip install -r requirements-docs.txt
python -m mkdocs serve
```

You need Python 3.12 or later. The skill pages are made from each `SKILL.md`, so edit the skill and not the page.
