# Lessons

Writes what an agent learned into your rules and skills. It does so before the agent forgets older work, so that the next one knows it. Ask whether the work gets better, and it counts how many recent commits needed a fix.

<img src="window.webp" width="760" alt="Somebody asks that a mistake doesn't happen again. The agent writes one line into AGENTS.md, and the next agent reads it.">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install lessons
```

## What gets written down

When a session gets too long, the agent has to drop most of what it read. Right before that, it goes through the work once more. What did you correct? Which cause was hard to find? Which line in `AGENTS.md` was wrong? Then it fixes that line, adds a check, or changes the code so that the mistake can't happen again.

The conversation says `Learned: the next one reads it in shop/AGENTS.md`, and the edit waits for your next commit. To add an instruction of your own, such as where lessons for all your projects go, open `/config` and look for `What else to write down`.

## Skills for this repository

A skill in `~/.agents/skills` can say where it belongs. Every agent that starts there is then told its name:

```yaml
metadata:
  github: https://github.com/my-org/my-project
```

The address of an organization or a branch works too. If a skill builds on another one, add `parent: my-org` beside it: the agent is then told about `my-org` first.

## Does the work get better?

Ask the agent. It compares your last 100 commits with the 100 before them: how many needed a fix within six hours, how long that took, and how much the code grew. If you have the kit [tasks](https://github.com/uael/furb-tasks), it also counts how often you had to come back to something.

One agent can act on this. Name it in `/config`, `Agent that improves the work`, for the project. Once three pieces of work needed a fix, or had you come back to them, it looks for the cause they share and changes how the work is done. If that happens just as often two days later, it takes the change back. The kit [schedule](https://github.com/uael/furb-schedule) reminds it.

## Limits

- Fixes and growth are counted only in a git repository. Only commits that begin with `fix`, `revert` or `hotfix` count as a fix.
- Its license is Apache 2.0. furb itself has the AGPL 3.
