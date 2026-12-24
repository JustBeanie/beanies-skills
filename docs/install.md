---
title: Install
description: Install all of the skills or just one, update them, and remove them again
template: skill.html
---

# Install

<p class="lead">Pick one way. You can always install a single skill first and add the rest later.</p>

=== "With npx"

    You need [Node.js](https://nodejs.org/) and Git. Run this in your project:

    ```sh
    npx skills add JustBeanie/beanies-skills
    ```

    It asks which skills you want and which agent to install them for.

    | To | Add |
    |---|---|
    | install one skill | `--skill find-bugs` |
    | use them in every project | `--global` |
    | see the list and install nothing | `--list` |

    `skills` is a separate open source tool, not part of this project. It reports installs anonymously. Add `--no-telemetry` to turn that off.

=== "With Git on Windows"

    ```powershell
    git clone https://github.com/JustBeanie/beanies-skills
    cd beanies-skills
    powershell -ExecutionPolicy Bypass -File install.ps1
    ```

    This links every skill into `~\.claude\skills`, for use in all your projects. Keep the folder, because the links point to it. A skill you already have under the same name is left alone.

=== "By hand"

    Copy the folders you want from [`skills/`](https://github.com/JustBeanie/beanies-skills/tree/master/skills) into one of these:

    | Folder | Where Claude Code uses it |
    |---|---|
    | `~/.claude/skills/` | in all your projects |
    | `.claude/skills/` in a project | in that project only |

    For another agent that reads the [Agent Skills format](https://agentskills.io/), look up its skills folder in its own documentation.

## Check that it worked

Start a new session and ask for something a skill covers:

> How does this project work?

The agent should open [Map a codebase](skills/map-a-codebase.md). In Claude Code you can also type `/` to see the skills you have.

## What the skills need

Most of them are plain text and need nothing. [Find past work](skills/find-past-work.md) and [Tidy a repo](skills/tidy-a-repo.md) each come with a small script that needs Python 3.11 or later. Neither script changes your files or sends anything anywhere.

## Update

| Installed with | Run |
|---|---|
| npx | `npx skills update` |
| Git | `git pull` in the folder you cloned. Run `install.ps1` again to get new skills |
| your own copy | copy the folders again |

## Remove

With npx, run `npx skills remove` and choose. Otherwise, delete the skill's folder or link from your agent's skills folder.
