"""What the agents of this project read and said, and what they waited for, found on the machine and not in the memory of the one who seeks. And whether a change of how they work lowered the number that it named."""
import json as _json, re as _re, shlex as _shlex

def search_logs(pattern, who="", kinds="ask,answer,say", most=60):
  """Find a regular expression in the logs of all agents of this project, also of those that ended, the newest rows last. You read them with no print: await search_logs("red door|blue gate"). who takes some of them by name, as "main,tests". kinds="wrote,done" finds in their programs and in what came of them, which is long."""
  return bash(f"python3 - {_shlex.join([pattern, kinds, str(most), who])}", _OWN + _FINDS, show=span(), ok=None)

def where_time_goes(hours=4):
  """What all agents of this project did with their time in the last hours, in half a minute: how long a model worked, how long they waited with nothing else to do, and for which commands, the most first. You read it with no print. Begin with it: a cause that you remember is seldom the largest."""
  return bash(f"python3 - {hours:g} ''", _OWN + _SPENDS, show=span(), ok=None, timeout=1200)

async def try_change(what, number, undo, called, after="2d"):
  """Write down a change of how all work, before you make it, with a number that git does not hold and that it shall lower. Nobody else has to look: it is counted now over as long a time as after says, and again once that time is over, with no model. When it is lower the change stays and you hear nothing. Else you are woken with undo, your words on how to take it away.
  number is a command whose last line is a number and which finds in $HOURS how many hours it shall count. called says what it counts, in up to six words that people read. For the rounds, what came back, the repaired commits and the minutes until a repair, commit the change with the last line `Lowers: repaired` in place of this: trend() judges it."""
  if number in ("repaired", "minutes", "rounds", "again"): raise Refused(f"Commit the change with the last line `Lowers: {number}`. The kit lessons counts it before and after, and trend() shows it")
  if "schedule" not in kits: raise Refused("The kit schedule is off. await kit('schedule') brings it")
  hours = kits["schedule"]["_span"](after) / 3600
  before = await _counted(number, hours)
  if before <= 0: raise Refused(f"{called} is {before:g} now, so nothing can lower it. Name the number that made you want this change")
  await _noted({"what": what, "number": number, "called": called, "undo": undo, "hours": hours, "at": int(loop.time()), "before": before, "after": None})
  names["judge_changes"] = judge_changes  # a job finds its def by its name, also after a compact
  await kits["schedule"]["schedule"](judge_changes, after=after)
  return f"{called} is {before:g} before the change"

async def judge_changes():
  """Say which changes of how all work lowered nothing, once their time is over."""
  told = []
  for row in await _changes():
    if row.get("gone") or row["after"] is not None or loop.time() < row["at"] + row["hours"] * 3600 - 60: continue
    goes = f"Take it away now: {row['undo']}. Then await took_away({row['what']!r}), and look for another cause."
    try: after = await _counted(row["number"], row["hours"])
    except Refused as why:
      told.append(f"Nobody can say whether this change helped: {row['what']}. {why}\nCount it by another number with try_change(), or: {goes}")
      continue
    await _noted({**row, "after": after})
    if after >= row["before"]: told.append(f"This change lowered nothing: {row['what']}. {row['called']} was {row['before']:g} and is {after:g}. {goes}")
  return "\n\n".join(told)

async def took_away(what):
  """Say that a change which lowered nothing is gone, by the words that try_change() had."""
  rows = await _changes()
  if not (row := next((row for row in rows if row["what"] == what), None)): raise Refused(f"no change has these words. There are: {'; '.join(row['what'] for row in rows) or 'none'}")
  await _noted({**row, "gone": True})

async def _changes():
  """Each change as it was written last."""
  rows = [_json.loads(line) for line in (await bash('cat "$FURB_PROJECT/changes" 2>&-', ok=None)).splitlines() if line[:1] == "{"]
  return [*{row["what"]: row for row in rows}.values()]

async def _counted(number, hours):
  last = ((await bash(f"export HOURS={hours:g}; {number}")).strip().splitlines() or [""])[-1]
  if len(found := _re.findall(r"-?\d+(?:\.\d+)?", last)) != 1: raise Refused(f"the last line has to hold one number, and it is: {last[:200]!r}")
  return float(found[0])

def _noted(row): return bash('cat >> "$FURB_PROJECT/changes"', _json.dumps(row) + "\n")

_OWN = r"""
import os, sqlite3, sys
home, project = os.environ["FURB_HOME"], os.path.basename(os.environ["FURB_PROJECT"].rstrip("/"))
who = [name for name in sys.argv[-1].split(",") if name]
def opened(path): return sqlite3.connect("file:%s?mode=ro%s" % (path, "" if os.path.exists(path + "-wal") else "&immutable=1"), uri=True, timeout=5)  # one at rest has no memory file, and a reader may make none
those = [(name, "%s/sessions/%s/log" % (home, id)) for id, name in opened(home + "/index").execute("select id, name from session where project = ?", (project,)) if not who or name in who]
those = [(name, log) for name, log in those if os.path.exists(log)]
"""

_FINDS = r"""
import re, time
from concurrent.futures import ThreadPoolExecutor
pattern, kinds, most = sys.argv[1:4]
find, kinds, found = re.compile(pattern, re.I).search, kinds.split(","), {}
def seek(one):
  name, log = one
  try:
    for row, at, kind, said in opened(log).execute("select row, at, kind, said from log where kind in (%s)" % ",".join("?" * len(kinds)), kinds):
      hit = find(said)
      if hit: found.setdefault((at, row, kind), (name, said[max(0, hit.start() - 150):hit.start() + 350]))  # a copy holds the rows of its first one too
  except sqlite3.Error as why: print("not read: %s, %s" % (name, why))
with ThreadPoolExecutor(16) as pool: list(pool.map(seek, those))  # a cold disk gives many logs side by side as fast as one
rows = sorted(found.items())
print("%d rows of %d logs hold it%s" % (len(rows), len(those), ", and here are the last %s" % most if len(rows) > int(most) else ""))
for (at, row, kind), (name, said) in rows[-int(most):]: print(time.strftime("%d %b %H:%M", time.localtime(at)), name, row, kind + ":", said.replace("\n", " "))
"""

_SPENDS = r"""
import collections, json, re, statistics, time
from concurrent.futures import ThreadPoolExecutor
hours = float(sys.argv[1]); end = time.time(); start = end - hours * 3600; spent, waits, seen = collections.Counter(), [], []
def words(said):  # what a command does in a few words, the same for each time that it ran
  try: said = json.loads(said)[1]
  except (ValueError, LookupError): said = said.partition('","')[2]
  said = re.sub(r"^(\s*(cd|export|mkdir|rm)\b[^;&]*(;|&&)|\s*\(|\s*\w+=\S*)+", "", said.replace("\\n", " "))
  said = [word.strip("\\'\"();") for word in re.sub(r"[^\s'\"=(]*/", "", said).split() if word[0] != "-"]
  return (next((word for word in said[:9] if re.search(r"\w\.(py|sh|js|ts|rb)$", word)), "") or " ".join(said[:3]))[:60] or "?"
def look(one):
  (name, log), calls, runs = one, {}, []
  try:
    db = opened(log); low, high = 0, db.execute("select coalesce(max(row), 0) + 1 from log").fetchone()[0]
    while low < high:  # the time has no index, and it grows with the row
      half = (low + high) // 2; at = db.execute("select at from log where row >= ? order by row limit 1", (half,)).fetchone()
      low, high = (half + 1, high) if at and at[0] < start else (low, half)
    rows = db.execute("select row, at, kind, by, substr(said, 1, case kind when 'done' then 60 else 1200 end), substr(said, -40) from log where row >= ? and kind in ('reply', 'bash', 'ask', 'done') order by row", (low,)).fetchall()
  except sqlite3.Error as why: return print("not read: %s, %s" % (name, why))
  for row, at, kind, by, said, tail in rows:
    if kind == "done":
      key = re.match(r'\["done",\s*"(\w+)"', said)
      if key and key[1] in calls: code = re.search(r",\s*(-?\d+)\],\s*null\]$", tail); runs.append((*calls.pop(key[1]), at, int(code[1]) if code else 0))
      continue
    if by is None or kind == "bash" and not by: continue  # a command of a kit can run for days, and nobody waits for it
    if kind == "reply":  # one that a stop cut has no end of its own
      for one in [one for one in calls if one[:5] == "reply"]: runs.append((*calls.pop(one), at, 0))
    calls["%s%d" % (kind, row)] = (kind, at, said)
  if sum(run[0] == "reply" for run in runs) < 8: return
  seen.append(name); runs += [(*one, end, 0) for one in calls.values() if one[0] == "bash" and one[1] > end - 1800]
  live, last, idle = set(), start, collections.Counter()
  for at, way, n in sorted(mark for n, run in enumerate(runs) for mark in ((run[1], 1, n), (run[3], -1, n))):
    kinds = {runs[one][0] for one in live}; part = next((kind for kind in ("reply", "bash", "ask") if kind in kinds), "rest"); spent[part] += at - last
    if part == "bash": idle[max((one for one in live if runs[one][0] == "bash"), key=lambda one: runs[one][1])] += at - last
    last = at; live.add(n) if way > 0 else live.discard(n)
  spent["rest"] += end - last
  waits.extend((idle[n], runs[n][3] - runs[n][1], name, runs[n][4], words(runs[n][2])) for n in idle)
now = [one for one in those if max(os.path.getmtime(at) for at in (one[1], one[1] + "-wal") if os.path.exists(at)) > start]
with ThreadPoolExecutor(8) as pool: list(pool.map(look, now))
print("%d agents with 8 replies or more in the last %g h: %.1f h a model worked, %.1f h they waited for a command of their own with nothing else to do, %.1f h for the answer of somebody, and %.1f h nothing ran" % (len(seen), hours, *(spent[part] / 3600 for part in ("reply", "bash", "ask", "rest"))))
kinds = collections.defaultdict(list); [kinds[one[4]].append(one) for one in waits]
print("\nWhat they waited for, by the first words of it: hours, how many, the median of its seconds, how many met their time limit")
for kind, ones in sorted(kinds.items(), key=lambda one: -sum(x[0] for x in one[1]))[:20]: print("%6.1f h %5d %6.0f s %4d  %s" % (sum(x[0] for x in ones) / 3600, len(ones), statistics.median(x[1] for x in ones), sum(x[3] == 124 for x in ones), kind))
print("\nBy how long the command took:", ", ".join("%.1f h in %d %s" % (sum(x[0] for x in ones) / 3600, len(ones), said) for said, ones in ((said, [x for x in waits if low <= x[1] < high]) for low, high, said in ((0, 60, "below a minute"), (60, 180, "up to three"), (180, 9e9, "above that")))))
print("\nThe longest:", *("%6.0f s %s: %s" % (x[0], x[2], x[4]) for x in sorted(waits, reverse=True)[:8]), sep="\n")
"""
