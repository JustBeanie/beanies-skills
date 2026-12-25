---
template: home.html
title: Beanie's Skills
description: Short skills that teach a coding agent how to find bugs, plan, tidy up and write plainly
hide:
  - navigation
  - toc
hero:
  title: Beanie’s
  accent: Skills
  text: Ways of working worth keeping. Short skills that your coding agent opens only when the job calls for one.
  size: [1942, 809]
  layers: # assets/build.py makes them
    - images/sky.webp
    - images/range.webp
    - images/foothills.webp
    - images/summit.webp
  actions:
    - label: Install the skills
      url: install/
    - label: See the skills
      url: "#skills"
---

<section class="guide-row" id="try" markdown>
<div markdown>

## Ask as you always do

You don't have to remember any names. The agent sees one short description of each skill, and opens the one that fits your request.

Pick a request to see which skill is meant for it. These are written examples, not a live agent.

[How skills work](how-it-works.md)

</div>
<!-- picker -->
</section>

<section class="guide-block" id="skills" markdown>

## Three kinds of work

<!-- shelf -->

</section>

<section class="guide-row" markdown>
<div markdown>

## Every skill knows when to stop

Each one starts with a line that says when the job is done, so the agent has something to check itself against. The steps after it fit on about a page, and give the reason for any rule that isn't obvious.

[Write one of your own](add-a-skill.md)

</div>
<figure class="excerpt">
<figcaption>From <a href="skills/make-it-faster/">Make it faster</a></figcaption>
<blockquote>Done when a repeated measurement shows the goal was met and the output is the same as before.</blockquote>
</figure>
</section>

<section class="guide-block closing" markdown>

## Take them with you

```sh
npx skills add JustBeanie/beanies-skills
```

You choose which skills to install and for which agent. There are [other ways to install](install.md) if you don't use Node.js.

</section>
