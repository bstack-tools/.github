<div align="center">

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/hero-mobile-dark.png">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/hero-mobile-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/hero-dark.png">
  <img src="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/hero-light.png" width="100%" alt="bstack. Less friction. More building. Stacky, a smiling neon-green block stack with a sprout, waves hello.">
</picture>

<br>

**Developer tools that help you and your coding agent understand each other.**<br>
Show your agent what you mean. Keep what it learns. Catch the notes that went stale.

<br>

[**🔍 ContextLens**](https://github.com/bstack-tools/ContextLens) &nbsp;·&nbsp; [**🐘 ALL**](https://github.com/bstack-tools/all-agent-learning-loop) &nbsp;·&nbsp; [**🏁 Baton**](https://github.com/bstack-tools/baton) &nbsp;·&nbsp; [**👋 Say hi**](https://github.com/Brendan-Lim)

<sub>Works alongside Claude Code, Codex and friends &nbsp;·&nbsp; Built in Singapore</sub>

</div>

<br>

## 🌱 Hi, I'm Stacky!

I look after **bstack**, a little toolbox for people who build with coding agents. Every tool here started as an itch: that moment when you can *see* exactly what's wrong, but explaining it to your agent takes longer than fixing it yourself.

So far there are three tools in the stack:

| | Tool | It helps you… | Status |
|:-:|---|---|---|
| 🔍 | **[ContextLens](https://github.com/bstack-tools/ContextLens)** | show your agent the UI problem instead of describing it | [![Latest ContextLens release](https://img.shields.io/github/v/release/bstack-tools/ContextLens?style=flat-square&color=39FF88&label=out%20now)](https://github.com/bstack-tools/ContextLens/releases/latest) |
| 🐘 | **[Agent Learning Loop (ALL)](https://github.com/bstack-tools/all-agent-learning-loop)** | teach your agent how you like to work, one correction at a time | [![Latest ALL release](https://img.shields.io/github/v/release/bstack-tools/all-agent-learning-loop?style=flat-square&color=39FF88&label=out%20now)](https://github.com/bstack-tools/all-agent-learning-loop/releases/latest) |
| 🏁 | **[Baton](https://github.com/bstack-tools/baton)** | catch the notes that went stale before your agent trusts them | [![Latest Baton release](https://img.shields.io/github/v/release/bstack-tools/baton?style=flat-square&color=39FF88&label=out%20now)](https://github.com/bstack-tools/baton/releases/latest) |

<br>

## 🔍 ContextLens: give your agent eyes.

<a href="https://github.com/bstack-tools/ContextLens">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-mobile-dark.png">
    <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-mobile-light.png">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-dark.png">
    <img src="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-light.png" width="100%" alt="ContextLens. Give your agent eyes. Stop explaining your UI. Just show it. The ContextLens character peeks over a window with a marked area and the note CL-001: Align these buttons.">
  </picture>
</a>

You spot it straight away: the button that's a few pixels off, the avatar that doesn't line up. Explaining it is the slow part. **ContextLens** is a native Mac app that captures the window you're building, lets you mark what should change, and hands your agent a tidy package with the picture, the mark and your instruction together.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-steps-mobile-dark.png">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-steps-mobile-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-steps-dark.png">
  <img src="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/contextlens-steps-light.png" width="100%" alt="Four steps: Capture, Review, Mark Up, Hand Off.">
</picture>

**Capture** the window you're working on → **Review** the states it kept → **Mark Up** what should change → **Hand Off** a folder and a ready-made prompt to Claude Code, Codex or any agent that can read files.

```sh
brew install --cask Brendan-Lim/tap/contextlens
```

<sub>Native macOS &nbsp;·&nbsp; Local capture, no account &nbsp;·&nbsp; MIT licensed</sub>

**[Explore ContextLens →](https://github.com/bstack-tools/ContextLens)** &nbsp; [Download](https://github.com/bstack-tools/ContextLens/releases) · [Get started](https://github.com/bstack-tools/ContextLens#get-started)

<br>

## 🐘 Agent Learning Loop (ALL): make every correction count.

<a href="https://github.com/bstack-tools/all-agent-learning-loop">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/hero-mobile-dark.webp">
    <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/hero-mobile-light.webp">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/hero-dark.webp">
    <img src="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/hero-light.webp" width="100%" alt="Agent Learning Loop (ALL). Make every correction count. A smug clay elephant with a knot in its trunk, next to the lesson it kept: keep the click handler.">
  </picture>
</a>

You tell your agent it forgot the click handler. It puts it back. Next week, in a new session, it forgets again. **Agent Learning Loop (ALL)** notices the correction, has your own agent write down what went wrong and what keeps it fixed, and reminds it the next time it matters. **The more you use it, the better your agent knows how you like to work**, and the smoother each session gets.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/steps-mobile-dark.webp">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/steps-mobile-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/steps-dark.webp">
  <img src="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/steps-light.webp" width="100%" alt="Four steps, acted out by the elephant: Correct, Learn, Approve, Remind.">
</picture>

**Correct** your agent as usual → it **Learns** what went wrong and writes the lesson → you **Approve** it with one key → ALL **Reminds** your agent when a later prompt touches the same thing. Nothing is kept without your yes.

<a href="https://github.com/bstack-tools/all-agent-learning-loop">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/still-mobile-dark.webp">
    <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/still-mobile-light.webp">
    <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/still-dark.webp">
    <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/still-light.webp">
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/demo-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/demo-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/demo-dark.svg">
    <img src="https://raw.githubusercontent.com/bstack-tools/all-agent-learning-loop/main/docs/media/readme/demo-light.svg" width="100%" alt="A real run with Claude Code. You correct the agent, press y to keep the lesson, and in a new session ALL reminds it, so the click handler stays.">
  </picture>
</a>

```sh
brew install Brendan-Lim/tap/bstack-all
```

<sub>Claude Code and Codex &nbsp;·&nbsp; macOS and Linux &nbsp;·&nbsp; Runs on your computer &nbsp;·&nbsp; MIT licensed</sub>

**[Explore ALL →](https://github.com/bstack-tools/all-agent-learning-loop)** &nbsp; [Install](https://github.com/bstack-tools/all-agent-learning-loop#install) · [Releases](https://github.com/bstack-tools/all-agent-learning-loop/releases)

<br>

## 🏁 Baton: catch the handoff that went stale.

<a href="https://github.com/bstack-tools/baton">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/hero-mobile-dark.webp">
    <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/hero-mobile-light.webp">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/hero-dark.webp">
    <img src="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/hero-light.webp" width="100%" alt="Baton. Catch the handoff that went stale. Dash, a winking relay baton, is passed from one runner to the next. He waves a flag that says stale and holds up a HANDOFF.md with each claim checked.">
  </picture>
</a>

Your agent starts a new session by reading the notes the last one left. They say the work is on a branch that was merged and deleted last week, and it believes them. **Baton** checks `HANDOFF.md`, `AGENTS.md` and `CLAUDE.md` against git and GitHub, and points at the lines that are no longer true before your agent relies on them.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/checked-mobile-dark.webp">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/checked-mobile-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/checked-dark.webp">
  <img src="https://raw.githubusercontent.com/bstack-tools/baton/main/docs/media/checked-light.webp" width="100%" alt="Four claims in a handoff and what git says: the branch was merged and deleted, a file changed, a file was removed, and there is no lint script.">
</picture>

After one setup command, it runs by itself when a session starts and when your agent opens a handoff. It never edits your notes: your agent offers the fix, and you say yes.

```sh
brew install Brendan-Lim/tap/baton
baton setup
```

<sub>Claude Code and Codex &nbsp;·&nbsp; macOS and Linux &nbsp;·&nbsp; Reads only &nbsp;·&nbsp; MIT licensed</sub>

**[Explore Baton →](https://github.com/bstack-tools/baton)** &nbsp; [Install](https://github.com/bstack-tools/baton#install) · [Releases](https://github.com/bstack-tools/baton/releases)

<br>

## 💚 How bstack tools behave

<table>
<tr>
<td width="50%" valign="top">
<b>👀 Show, don't describe</b><br>
Screenshots, marks and evidence beat paragraphs. Your agent gets the real thing, not your best guess at describing it.
</td>
<td width="50%" valign="top">
<b>🏠 Your machine, your call</b><br>
Capture happens locally. You decide what gets handed off, and which lessons are kept.
</td>
</tr>
<tr>
<td valign="top">
<b>🎯 Small and sharp</b><br>
Each tool does one job well and fits the agent you already use. No new platform to move into.
</td>
<td valign="top">
<b>🔁 Fix it once</b><br>
A correction should make the next session better too, not just this one.
</td>
</tr>
</table>

<br>

<div align="center">

<img src="https://raw.githubusercontent.com/bstack-tools/.github/main/profile/assets/stacky-wave.png" width="200" alt="Stacky winks and waves goodbye.">

**bstack grows out of the tools I wish I had while building.**<br>
Got an idea or a papercut? Open an issue in the project it belongs to. Stacky reads them all.

<sub>Made with 💚 by <b><a href="https://github.com/Brendan-Lim">Brendan Lim</a></b> in Singapore</sub>

</div>
