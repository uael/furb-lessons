# Lessons from work, a kit of [furb](https://github.com/uael/furb2)

What the work taught stands where the next one looks, and the way of working changes when the same kind of fault comes back. In [furb](https://github.com/uael/furb2) an agent keeps its Python over a compact, but not what it read. So it writes the lesson down first.

To begin, type `/install uael/furb-lessons`.

- **Before its past goes**, an agent puts what a person corrected, a cause that was hard to find and a wrong line of a rule file into the first place that can hold it: code, a check, the nearest line of `AGENTS.md` or of a skill. A text loses at least as much as it wins. One row in the window says so: `Learned: the next one who works there reads AGENTS.md`.
- **At its start** an agent reads which of your skills in `~/.agents/skills` name its folder, and turns on only what its task needs. A skill names an organization, a repository or a branch, and is told behind its parent:

  ```yaml
  metadata:
    parent: my-org
    github: https://github.com/my-org/my-project
  ```
- **Once an hour** one agent of a project looks at what came back: commits that a `fix` followed within six hours and, with the kit [tasks](https://github.com/uael/furb-tasks), things to which you had to return. No model is asked for that. From three on, the agent seeks the cause that they share and changes how the work is done, in a commit whose last line is `Lowers: repaired`. When the number did not fall over the next 30 to 100 commits, it takes the change back.
- **Ask whether the work gets better**, and it says so in a sentence and a table.

Nobody looks each hour until you name who does, in `furb.toml` in the private folder of the project, `~/.furb/home/projects/<project>/`:

```toml
[kits.lessons]
owner = "main"  # the name of a session of this project
came_back = 3   # how many things bring a look
```

`also`, in your own `furb.toml`, adds your words to what each agent is asked before its past goes, such as where lessons for all your projects stand.

`agent.py` holds what an agent reads and does, `look.py` what git and your skills say, and `check.py` each of these promises with a planted fault. In the folder of furb: `PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B ~/.furb/home/kits/lessons/check.py`
