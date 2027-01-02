"""look: which skills name a folder, and what came back in the work there, by git.

A commit came back when a later `fix` or `revert` takes a line of it away within SOON, but for one with a note of `git notes --ref=found`, which mends what a check named before anybody met it. Where it changes code, a page or a test that it takes along says nothing: 20 of 107 stood there by such a line alone."""
import glob, os, re, statistics, subprocess

SOON = 6 * 3600  # of 465 repairs in one repository four fifths came within six hours
SPAN = 100  # commits that one number is made of
NAMES = "rounds", "again", "repaired", "minutes"
MEND = re.compile(r"(?i)(fix|revert|hotfix)\b")
BESIDE = re.compile(r"(?i)\.(md|rst|txt)$|[/._](tests?|specs?|checks?)[/._]")  # a page or a test

def commits(folder):
  """The last commits, the oldest first, each with who repaired it and after how many seconds, and what git says when it can read none."""
  try: said = subprocess.run(["git", "--no-optional-locks", "-C", os.path.expanduser(folder), "log", "-n", str(5 * SPAN), "--no-merges", "--reverse", "-p", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "--notes=found",
    "--format=%x01%H%x02%ct%x02%s%x02%N%x02"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=9, env={**os.environ, "LC_ALL": "C"})
  except FileNotFoundError: return [], "it is not installed here"
  if said.returncode: return [], " ".join(map(str.strip, said.stderr.decode(errors="replace").splitlines())).removeprefix("fatal: ")[:3000]
  every, wrote = [], {}
  for part in said.stdout.decode(errors="replace").split("\x01")[1:]:
    hash, at, title, found, patch = part.split("\x02", 4)
    one = {"hash": hash[:9], "at": int(at), "title": title, "grew": 0, "by": None, "after": None}
    came, path, body, code = [], "", False, any(not BESIDE.search(row) for row in re.findall("(?m)^diff --git .*", patch))
    for line in patch.split("\n"):
      if line.startswith("diff --git "): path, body = line, False
      elif line.startswith("@@"): body = True
      elif body and line[:1] == "+": one["grew"] += 1; came.append((path, line[1:].strip()))
      elif body and line[:1] == "-":
        one["grew"] -= 1
        old = wrote.get((path, line[1:].strip()))
        if old and not (code and BESIDE.search(path)) and MEND.match(title) and not found.strip() and not old["by"] and (took := one["at"] - old["at"]) <= SOON: old["by"], old["after"] = title, took
    wrote.update({line: one for line in came if len(line[1]) > 12})  # a shorter one, such as a bracket, does not say who wrote it
    every.append(one)
  return every, ""

def rounds(one): return len(one.get("from", []))  # how often a person spoke of it

def number(name, those):
  """One number of these commits or things, or None where nothing was counted."""
  if not those: return None
  if name == "minutes": return round(statistics.median(took)) if (took := [one["after"] / 60 for one in those if one["by"]]) else None
  if name == "rounds": return round(statistics.mean(map(rounds, those)), 1)
  return round(100 * sum(bool(one["again" if name == "again" else "by"]) for one in those) / len(those))

def came_back(folder, things, since, now):
  """things are the tasks of the kit tasks, each with all that people said of it."""
  every, lacks = commits(folder)
  old = [one for one in every if now - one["at"] >= SOON]  # a younger one can still come back, so it counts neither way
  things = sorted((one for one in things if one["state"] == "done" and rounds(one)), key=lambda one: one["ended"])
  spans = lambda those, most: (those[-2 * most:-most], those[-most:])  # those before, and those now
  numbers = {name: [number(name, span) for span in (spans(things, 20) if name in NAMES[:2] else spans(old, SPAN))] for name in NAMES}
  numbers["grew"] = [sum(one["grew"] for one in span) if span else None for span in spans(every, SPAN)]
  back = [f"{one['hash']} {one['title']}: repaired after {one['after'] / 60:.0f} minutes by `{one['by']}`" for one in every if one["by"] and since < one["at"] + one["after"] + 3600 <= now]  # as its note comes behind it
  back += [f"{one['title']}: a person came back to it {one['again']} times, after {rounds(one)} rounds" for one in things if one["again"] and since < one["ended"] <= now]
  return {"numbers": numbers, "back": back, "lacks": lacks}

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
  if repo: own |= {(at := f"https://github.com/{repo[1]}/{repo[2]}"), f"{at}/tree/{git('symbolic-ref', '--short', '-q', 'HEAD')}"}
  own, found, out = {one.lower() for one in own}, {}, []
  for path in sorted(glob.glob(os.path.expanduser("~/.agents/skills/*/SKILL.md"))):
    with open(path, encoding="utf-8", errors="replace") as file: top = (re.match(r"---\n(.*?\n)---", file.read(), re.S) or ["", ""])[1]
    links, parent = re.search(r"(?m)^ +github:.*\n(?: +.*\n)*", top), re.search(r"(?m)^ +parent: *(\S+)", top)
    found[os.path.basename(os.path.dirname(path))] = {one.lower() for one in re.findall(r"https://github\.com/\S+", links[0])} if links else set(), parent and parent[1]
  def add(name, below=()):
    if name not in found or name in out or name in below: return
    add(found[name][1], (*below, name))
    out.append(name)
  for name, (links, _) in found.items():
    if links & own: add(name)
  return out
