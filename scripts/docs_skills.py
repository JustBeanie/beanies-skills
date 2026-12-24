# SPDX-License-Identifier: MIT
"""Make the site's skill pages from skills/*/SKILL.md, so the two can't drift apart.

MkDocs runs this as a hook. docs/catalog.json adds what a skill doesn't say itself: its group, two example
requests, and which skill to use next. The build stops when a skill is missing there.
"""

import html
import json
import re
from pathlib import Path

from mkdocs.exceptions import PluginError
from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parents[1]
REPO = "JustBeanie/beanies-skills"
HEAD = re.compile(r'\A---\nname: (?P<name>.+)\ndescription: "(?P<about>.+)"\n---\n\n# (?P<title>.+)\n\n(?P<done>Done when .+)\n')


def read():
    """The groups of the catalog, each skill with what its SKILL.md says."""
    catalog = json.loads((ROOT / "docs/catalog.json").read_text(encoding="utf-8"))
    for group in catalog["groups"]:
        for name, skill in group["skills"].items():
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            head = HEAD.match(text)
            if not head:
                raise PluginError(f"{name}: expected a description, a title and a line that starts with 'Done when'")
            # "What it does. Use when ... Not for ..."
            does, use, rest = re.fullmatch(r"(.+?\.) (Use when .+?\.)(?: (Not for .+))?", head["about"]).groups()
            skill |= {"title": head["title"], "done": head["done"], "does": does, "use": use, "not": rest,
                      "group": group["title"], "body": text[head.end():].strip(),
                      "scripts": sorted(p.name for p in (ROOT / "skills" / name).glob("scripts/*.py"))}
    listed = {name for group in catalog["groups"] for name in group["skills"]}
    present = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    if listed != present:
        raise PluginError(f"docs/catalog.json and skills/ differ: {', '.join(sorted(listed ^ present))}")
    return catalog


def sentence(text):
    return text[0].upper() + text[1:]


def body(text):
    """A skill's steps as this site's Markdown wants them: headings one level down, lists indented by four."""
    lines, code = [], False
    for line in text.split("\n"):
        code ^= line.lstrip().startswith("```")
        if not code and line.startswith("#"):
            line = "#" + line
        lines.append(re.sub(r"^(?: {3})+", lambda m: " " * (len(m[0]) // 3 * 4), line))
    return "\n".join(lines)


def page(name, skill, titles):
    asks = "\n".join(f"<li>{html.escape(ask)}</li>" for ask in skill["asks"])
    not_for = f'<div><dt>Not for</dt><dd>{sentence(skill["not"].removeprefix("Not for "))}</dd></div>' if skill["not"] else ""
    needs = "\nIt comes with a script that needs Python 3.11 or later. The script changes none of your files.\n" if skill["scripts"] else ""
    following = "\n".join(f"- [{titles[other]}]({other}.md) {why}" for other, why in skill["next"].items())
    return f"""---
title: {json.dumps(skill["title"])}
description: {json.dumps(skill["does"])}
template: skill.html
---

<p class="trail"><a href="../">Skills</a> <span aria-hidden="true">/</span> {skill["group"]}</p>

# {skill["title"]}

<p class="lead">{skill["does"]}</p>

```sh
npx skills add {REPO} --skill {name}
```
{needs}
<dl class="fit">
<div><dt>Use when</dt><dd>{sentence(skill["use"].removeprefix("Use when "))}</dd></div>
{not_for}
<div><dt>Done when</dt><dd>{sentence(skill["done"].removeprefix("Done when "))}</dd></div>
</dl>

## Ask for it

<ul class="asks">
{asks}
</ul>

In Claude Code you can also type `/{name}`.

## What the agent reads

{body(skill["body"])}

[Read the source on GitHub](https://github.com/{REPO}/tree/master/skills/{name}){{ .source }}

## Where to go next

{following}
"""


def shelf(catalog, prefix):
    """Every skill, by group."""
    out = []
    for group in catalog["groups"]:
        cards = "\n".join(f'<li><a href="{prefix}{name}/"><strong>{skill["title"]}</strong><span>{skill["does"]}</span></a></li>'
                          for name, skill in group["skills"].items())
        out.append(f'<section class="group">\n<div><h3>{group["title"]}</h3><p>{group["text"]}</p></div>\n<ul>\n{cards}\n</ul>\n</section>')
    return "\n".join(out)


def picker(catalog):
    """Example requests next to the skill that fits. Without JavaScript, all of them show."""
    skills = {name: skill for group in catalog["groups"] for name, skill in group["skills"].items()}
    out = []
    for name in catalog["picker"]:
        skill = skills[name]
        out.append(f"""<div class="turn"><p class="ask">{html.escape(skill["asks"][0])}</p>
<div class="answer"><p class="opens">Opens <a href="skills/{name}/">{name}</a></p>
<p>{skill["use"]}</p><p class="done">{skill["done"]}</p></div></div>""")
    out.append("""<div class="turn"><p class="ask">Fix the typo in this heading.</p>
<div class="answer"><p class="opens">Opens nothing</p>
<p>No description fits, so every skill stays closed and the agent just fixes the typo.</p></div></div>""")
    return '<div class="picker">' + "\n".join(out) + "</div>"


def on_config(config):
    catalog = read()
    pages = [{group["title"]: [f"skills/{name}.md" for name in group["skills"]]} for group in catalog["groups"]]
    config.nav = [{"Skills": [{"All skills": "skills/index.md"}, *pages]} if "Skills" in item else item for item in config.nav]
    return config


def on_files(files, config):
    catalog = read()
    skills = {name: skill for group in catalog["groups"] for name, skill in group["skills"].items()}
    titles = {name: skill["title"] for name, skill in skills.items()}
    for name, skill in skills.items():
        files.append(File.generated(config, f"skills/{name}.md", content=page(name, skill, titles)))
    files.append(File.generated(config, "skills/index.md", content=f"""---
title: All skills
description: Every skill in the collection, by the kind of work it helps with
template: skill.html
hide: [toc]
---

# All skills

<p class="lead">Install them all, or only the ones you want.</p>

```sh
npx skills add {REPO}
```

{shelf(catalog, "")}
"""))
    return files


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri == "index.md":
        catalog = read()
        markdown = markdown.replace("<!-- picker -->", picker(catalog)).replace("<!-- shelf -->", shelf(catalog, "skills/"))
    return markdown
