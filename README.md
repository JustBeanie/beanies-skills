<h1 align="center"><img src="assets/beanies-skills.webp" alt="Beanie's Skills" width="100%"></h1>

*Ways of working worth keeping.*

**[Read the docs](https://justbeanie.github.io/beanies-skills/)**

My own agent skills: short instructions that Claude Code, or any agent that reads the open Agent Skills format, opens only when a task needs them. They are general and fit any project.

<!-- skills -->
| Skill | What it does |
|---|---|
| [10xspeed](skills/10xspeed/SKILL.md) | Look for a tenfold speedup in a codebase by questioning its design, and measure every idea |
| [find-bugs](skills/find-bugs/SKILL.md) | Search existing code for real bugs in repeated passes, prove each one, and fix it |
| [find-past-work](skills/find-past-work/SKILL.md) | Search earlier Claude Code and Codex sessions on this computer for a decision, a command or a discussion |
| [make-it-faster](skills/make-it-faster/SKILL.md) | Make slow code, tests, builds or pages faster by measuring first and proving the gain |
| [map-a-codebase](skills/map-a-codebase/SKILL.md) | Learn an unfamiliar codebase quickly and write a short map of it |
| [plan-a-project](skills/plan-a-project/SKILL.md) | Turn a project idea into a written plan and an ordered list of tasks before any code |
| [save-as-a-skill](skills/save-as-a-skill/SKILL.md) | Turn work that keeps coming back into a skill for this collection |
| [split-a-big-file](skills/split-a-big-file/SKILL.md) | Split an oversized source file or class into smaller ones without changing what it does |
| [tidy-a-repo](skills/tidy-a-repo/SKILL.md) | Review and clean up leftover Git branches, worktrees, stashes and committed junk without losing work |
| [write-a-readme](skills/write-a-readme/SKILL.md) | Write or repair a README or a changelog so a stranger can decide, install and use the project |
| [write-plainly](skills/write-plainly/SKILL.md) | Rewrite prose so it reads like a person wrote it for a busy reader: README text, docs, issues, posts, release notes, messages |
<!-- /skills -->

## Install

With [Node.js](https://nodejs.org/), pick the skills you want:

```sh
npx skills add JustBeanie/beanies-skills
```

Or link all of them from a clone. You need Git, and Python 3.11 or later for the two skills that have a script. On Windows:

```powershell
git clone https://github.com/JustBeanie/beanies-skills
cd beanies-skills
powershell -ExecutionPolicy Bypass -File install.ps1
```

It links each skill into `~\.claude\skills`, so keep the clone: `git pull` there also updates the installed ones. A skill you already have under the same name is left alone. Elsewhere, link or copy the folders in `skills/` into `~/.claude/skills/`.

## Add one

Ask for the `save-as-a-skill` skill, or do it by hand: write `skills/<name>/SKILL.md`, add it to `docs/catalog.json` for the docs site, then run

```sh
python check.py --list
python -m unittest discover -s tests
```

`check.py` refuses a missing "Use when" or "Done when" and broken links, and searches every file for secrets, private addresses and personal paths. To have it catch words of your own, such as a home domain, list them in `private-words.txt`, one a line; Git ignores that file. It can't tell whether a skill is any good. Try it on a real task.

The artwork is made by `assets/build.py`, which knits the hat stitch by stitch. It needs Pillow, NumPy and, for the header, the Inter font, which nothing else here does.

To see the docs site, run `python -m pip install -r requirements-docs.txt` and `python -m mkdocs serve`. Its skill pages are made from each `SKILL.md`. GitHub publishes it from `master`.

## Problems and ideas

Open an issue on [GitHub](https://github.com/JustBeanie/beanies-skills/issues). That repository is a mirror: each sync overwrites its branches, so a pull request can't be merged there. If I take yours, I add it to the source by hand and credit you.

## License

[MIT](LICENSE)
