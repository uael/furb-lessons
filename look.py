"""look: which skills name a folder, what came back in the work there, and whether less does. It reads git, asks no model and keeps nothing.

A commit came back when one whose title begins with `fix` or `revert` changes or takes away a line of it within SOON.
A commit with a line `Lowers: repaired`, or another word of NAMES, changed how the work is done. It is judged by as many commits after it as before."""
import glob, os, re, statistics, subprocess

SOON = 6 * 3600  # of 465 repairs in one repository four fifths came within six hours
SPAN, LEAST = 100, 30  # commits that one number is made of, and how many must stand after a change before it is judged
THINGS, FEW = 20, 8  # the same for the things of the list
NAMES = "rounds", "again", "repaired", "minutes"
MEND = re.compile(r"(?i)(fix|revert|hotfix)\b")

def commits(folder):
  """The last commits, the oldest first, each with who repaired it and after how many seconds."""
  said = subprocess.run(["git", "--no-optional-locks", "-C", os.path.expanduser(folder), "log", "-n", str(5 * SPAN), "--no-merges", "--reverse", "-p", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames",
    "--format=%x01%H%x02%ct%x02%s%x02%(trailers:key=Lowers,valueonly,separator=%x20)%x02"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=9)
  if said.returncode: raise RuntimeError(said.stderr.decode(errors="replace").strip())
  every, wrote = [], {}
  for part in said.stdout.decode(errors="replace").split("\x01")[1:]:
    hash, at, title, lowers, patch = part.split("\x02", 4)
    one = {"hash": hash[:9], "at": int(at), "title": title, "lowers": lowers.strip(), "grew": 0, "by": None, "after": None}
    came, path, body = [], "", False
    for line in patch.split("\n"):
      if line.startswith("diff --git "): path, body = line, False
      elif line.startswith("@@"): body = True
      elif body and line[:1] == "+": one["grew"] += 1; came.append((path, line[1:].strip()))
      elif body and line[:1] == "-":
        one["grew"] -= 1
        old = wrote.get((path, line[1:].strip()))
        if old and MEND.match(title) and not old["by"] and one["at"] - old["at"] <= SOON: old["by"], old["after"] = title, one["at"] - old["at"]
    for line in came:
      if len(line[1]) > 12: wrote[line] = one  # a shorter one, such as a bracket, does not say who wrote it
    every.append(one)
  return every

def rounds(one): return len(one.get("from", []))  # how often a person spoke of it

def number(name, those):
  """One number of these commits or things, or None where nothing was counted."""
  if name == "rounds": return round(statistics.mean(rounds(one) for one in those), 1) if those else None
  if name == "again": return round(100 * sum(one["again"] > 0 for one in those) / len(those)) if those else None
  if name == "repaired": return round(100 * sum(bool(one["by"]) for one in those) / len(those)) if those else None
  took = [one["after"] / 60 for one in those if one["by"]]
  return round(statistics.median(took)) if took else None

def came_back(folder, things, since, now):
  """All of it. things are the tasks of the kit tasks, each with all that people said of it."""
  every = commits(folder)
  old = [one for one in every if now - one["at"] >= SOON]  # a younger one can still come back, so it counts neither way
  things = sorted((one for one in things if one["state"] == "done"), key=lambda one: one["ended"])
  def spans(name, at=None):
    """Those before a moment and those after it, or the last two spans."""
    those, most, least, when = (things, THINGS, FEW, "ended") if name in NAMES[:2] else (old, SPAN, LEAST, "at")
    if at is None: return those[-2 * most:-most], those[-most:], least
    return [one for one in those if one[when] < at][-most:], [one for one in those if one[when] > at][:most], least
  numbers = {name: [number(name, span) for span in spans(name)[:2]] for name in NAMES}
  numbers["grew"] = [sum(one["grew"] for one in span) if span else None for span in (every[-2 * SPAN:-SPAN], every[-SPAN:])]
  changes, titles = [], {one["title"] for one in every}
  for one in every:
    if one["lowers"] not in NAMES: continue
    before, after, least = spans(one["lowers"], one["at"])
    was, is_ = number(one["lowers"], before), number(one["lowers"], after)
    how = "taken back" if f'Revert "{one["title"]}"' in titles else "too early" if len(after) < least or was is None else "lower" if (is_ or 0) < was else "not lower"
    changes.append({**one, "was": was, "is": is_, "how": how})
  back = [f"{one['hash']} {one['title']}: repaired after {one['after'] / 60:.0f} minutes by `{one['by']}`" for one in every if one["by"] and one["at"] + one["after"] > since]
  back += [f"{one['title']}: a person came back to it {one['again']} times, after {rounds(one)} rounds" for one in things if one["again"] and one["ended"] > since]
  return {"numbers": numbers, "back": back, "changes": changes}

def fitting(cwd):
  """The skills in ~/.agents/skills whose metadata `github` names the organization, the repository or the branch of a folder, each behind its `parent`."""
  cwd = os.path.abspath(os.path.expanduser(cwd))
  def git(*words):
    try: return subprocess.run(["git", "-C", cwd, *words], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=5).stdout.decode(errors="replace").strip()
    except OSError: return ""
  repo = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?/?$", git("config", "--get", "remote.origin.url"))
  above = re.search(r"/github\.com/([^/]+)", cwd)
  if not repo and not above: return []
  own = {f"https://github.com/{(repo or above)[1]}"}
  if repo: own |= {f"https://github.com/{repo[1]}/{repo[2]}", f"https://github.com/{repo[1]}/{repo[2]}/tree/{git('symbolic-ref', '--short', '-q', 'HEAD')}"}
  own, found, out = {one.lower() for one in own}, {}, []
  for path in sorted(glob.glob(os.path.expanduser("~/.agents/skills/*/SKILL.md"))):
    with open(path, encoding="utf-8", errors="replace") as file: top = re.match(r"---\n(.*?\n)---", file.read(), re.S)
    links, parent = re.search(r"(?m)^ +github:.*\n(?: +.*\n)*", top[1]) if top else None, re.search(r"(?m)^ +parent: *(\S+)", top[1]) if top else None
    found[os.path.basename(os.path.dirname(path))] = {one.lower() for one in re.findall(r"https://github\.com/\S+", links[0])} if links else set(), parent and parent[1]
  def add(name, below=()):
    if name not in found or name in out or name in below: return
    add(found[name][1], (*below, name))
    out.append(name)
  for name, (links, _) in found.items():
    if links & own: add(name)
  return out
