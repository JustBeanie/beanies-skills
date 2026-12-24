# Beanie's Skills

Read [README.md](README.md) first, and [save-as-a-skill](skills/save-as-a-skill/SKILL.md) before you add or change a skill.

- Write from scratch. Never copy or paraphrase a skill from a paid or unlicensed source, and don't open one to compare.
- Keep skills general. Something that only fits one project goes in that project's own repository.
- Scripts use only the Python standard library, and they read by default. One that changes something must say so in the skill.
- Before you finish, run `python check.py --list` and `python -m unittest discover -s tests`.
- The GitHub repository is a mirror that each sync overwrites. Change the source on Forgejo, never the copy on GitHub.
- Change the artwork in `assets/build.py` and run that script. Never edit the images by hand.
- The docs site makes its skill pages from `SKILL.md` and `docs/catalog.json` (`scripts/docs_skills.py`). Edit those, never a built page.
- Use American English and short, plain sentences.
