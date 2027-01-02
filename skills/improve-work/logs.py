"""What the agents of this project said, read out of their logs, and what they waited for. And whether a change of how they work lowered its number."""
import json as _json, re as _re, shlex as _shlex

def search_logs(pattern, who="", kinds="ask,answer,say", most=60):
  """Find a regular expression in the logs of all agents of this project, also of those that ended, the newest rows last. You read them with no print: await search_logs("red door|blue gate"). who takes some of them by name, as "main,tests". kinds="wrote,done" finds in their programs and in what came of them, which is long."""
  return bash(f"{_PYTHON} {_shlex.join([pattern, kinds, str(most), who])}", _OWN + _FINDS, show=span(), ok=None)

def where_time_goes(hours=4):
  """What all agents of this project did with their time in the last hours, in half a minute: how long a model worked, how long they waited with nothing else to do, and for which commands, the most first. You read it with no print."""
  return bash(f"{_PYTHON} {hours:g} ''", _OWN + _SPENDS, show=span(), ok=None, timeout=1200)

async def try_change(what, number, undo, called, after="2d"):
  """Write down a change of how all work, before you make it, with the number that it shall lower. It is counted now over as long a time as after says, and again behind that time, with no model. Only when it is not lower you are woken, with undo: how to take the change away.
  number is a command whose last line is a number and which finds in $HOURS how many hours it shall count. called says what it counts, in up to six words that people read."""
  if not (span_ := _re.fullmatch(r"([1-9]\d*)([dh])", after)): raise Refused(f"after takes a whole number of days or hours, as 2d or 12h, and not {after!r}")
  hours = int(span_[1]) * {"d": 24, "h": 1}[span_[2]]
  before = await _counted(number, hours)
  if before <= 0: raise Refused(f"{called} is {before:g} now, so nothing can lower it. Name the number that made you want this change")
  await _noted({"what": what, "number": number, "called": called, "undo": undo, "hours": hours, "at": int(loop.time()), "before": before, "after": None})
  if "schedule" in kits: await kits["schedule"]["schedule"](judge_changes, after=after)
  return f"{called} is {before:g} before the change" + f". The kit schedule is off, so call judge_changes() yourself after {after}" * ("schedule" not in kits)

async def judge_changes():
  """Count each change of how all work whose time is over. You read those that lowered nothing."""
  rows = [_json.loads(line) for line in (await bash('cat "$FURB_PROJECT/changes" 2>&-', ok=None)).splitlines() if line[:1] == "{"]
  for row in {row["what"]: row for row in rows}.values():  # each as it was written last
    if row["after"] is not None or loop.time() < row["at"] + row["hours"] * 3600 - 60: continue
    goes = f"Take it away now: {row['undo']}. Then look for another cause."
    try: said = "" if (after := await _counted(row["number"], row["hours"])) < row["before"] else f"This change lowered nothing: {row['what']}. {row['called']} was {row['before']:g} and is {after:g}. {goes}"
    except Refused as why: after, said = str(why)[:200], f"Nobody can say whether this change helped: {row['what']}. {why}\nCount it by another number with try_change(), or: {goes}"
    if said: tell("judge_changes", said, "reply")  # before the row, so that a stop loses none
    await _noted({**row, "after": after})

async def _counted(number, hours):
  last = ((await bash(f"export HOURS={hours:g}; {number}")).strip().splitlines() or [""])[-1]
  if len(found := _re.findall(r"-?\d+(?:\.\d+)?", last)) != 1: raise Refused(f"the last line has to hold one number, and it is: {last[:200]!r}")
  return float(found[0])

def _noted(row): return bash('mkdir -p "$FURB_PROJECT"; cat >> "$FURB_PROJECT/changes"', _json.dumps(row) + "\n")

_PYTHON = "$(uv run -q --no-project --no-python-downloads -p 3.14 python -c 'import sys; print(sys.executable)' 2>/dev/null || echo python3) -"

_OWN = r"""
import functools, json, os, re, sqlite3, sys, time
from concurrent.futures import ThreadPoolExecutor
try: from compression.zstd import decompress
except ImportError: pass
home, project = os.environ["FURB_HOME"], os.path.basename(os.environ["FURB_PROJECT"].rstrip("/"))
who = [name for name in sys.argv[-1].split(",") if name]
def opened(path): return sqlite3.connect("file:%s?mode=ro%s" % (path, "" if os.path.exists(path + "-wal") else "&immutable=1"), uri=True, timeout=5)  # one at rest has no memory file, and a reader may make none
lost = set()
@functools.lru_cache(16)
def unpacked(db, pack): return decompress(db.execute("select said from pack where one = ?", (pack,)).fetchone()[0])
def text(db, sha, most):  # what only an earlier life of the agent names is packed
  if one := db.execute("select substr(cast(text as blob), 1, ?) from text where sha = ?", (most, sha)).fetchone(): return one[0]
  try: pack, at, size = db.execute("select pack, at, size from packed where sha = ?", (sha,)).fetchone(); return unpacked(db, pack)[at:at + min(size, most)]
  except Exception: lost.add(sha); return b""
def whole(db, said, first=0, most=1 << 40):  # a text of over 1,000 bytes stands apart, and SQLite ends one at its first zero
  return re.sub(r'\{"the text":"(\w+)"\}', lambda one: json.dumps(text(db, one[1], most).decode(errors="replace"), ensure_ascii=False), said, count=first)
those = [(name, "%s/sessions/%s/log" % (home, id)) for id, name in opened(home + "/index").execute("select id, name from session where project = ?", (project,)) if not who or name in who]
those = [(name, log) for name, log in those if os.path.exists(log)]
def each(look, logs):  # a cold disk gives many side by side as fast as one
  def one(name, log):
    for last in 0, 1:  # one at rest can wake as it is read
      try: return look(name, opened(log))
      except sqlite3.Error as why: last and print("not read: %s, %s" % (name, why))
  with ThreadPoolExecutor(16) as pool: list(pool.map(one, *zip(*logs)))
  if lost: print("%d long texts are left out: older ones are packed, and only Python 3.14 reads them" % len(lost))
"""

_FINDS = r"""
pattern, kinds, most = sys.argv[1:4]
find, kinds, found = re.compile(pattern, re.I).search, kinds.split(","), {}
def flat(one): return "\n".join(map(flat, one.items() if isinstance(one, dict) else one)) if isinstance(one, (dict, list, tuple)) else str(one)
def seek(name, db):
  for row, at, kind, said in db.execute("select row, at, kind, said from log where kind in (%s)" % ",".join("?" * len(kinds)), kinds):
    said = flat(json.loads(whole(db, said))); hit = find(said)
    if hit: found.setdefault((at, row, kind), (name, said[max(0, hit.start() - 150):hit.start() + 350]))  # a copy holds the rows of its first one too
each(seek, those)
rows = sorted(found.items())
print("%d rows of %d logs hold it%s" % (len(rows), len(those), ", and here are the last %s" % most if len(rows) > int(most) else ""))
for (at, row, kind), (name, said) in rows[-int(most):]: print(time.strftime("%d %b %H:%M", time.localtime(at)), name, row, kind + ":", said.replace("\n", " "))
"""

_SPENDS = r"""
import collections, statistics
hours = float(sys.argv[1]); end = time.time(); start = end - hours * 3600; spent, waits, seen = collections.Counter(), [], []
def words(said):  # what a command does in a few words, the same for each time that it ran
  try: said = json.loads(said)[1]
  except (ValueError, LookupError): said = said.partition('","')[2]
  said = re.sub(r"^(\s*(cd|export|mkdir|rm)\b[^;&]*(;|&&)|\s*\(|\s*\w+=\S*)+", "", said.replace("\\n", " "))
  said = [word.strip("\\'\"();") for word in re.sub(r"[^\s'\"=(]*/", "", said).split() if word[0] != "-"]
  return (next((word for word in said[:9] if re.search(r"\w\.(py|sh|js|ts|rb)$", word)), "") or " ".join(said[:3]))[:60] or "?"
def look(name, db):
  calls, runs, low, high = {}, [], 0, db.execute("select coalesce(max(row), 0) + 1 from log").fetchone()[0]
  while low < high:  # the time has no index, and it grows with the row
    half = (low + high) // 2; at = db.execute("select at from log where row >= ? order by row limit 1", (half,)).fetchone()
    low, high = (half + 1, high) if at and at[0] < start else (low, half)
  rows = db.execute("select row, at, kind, by, substr(said, 1, case kind when 'done' then 60 else 1200 end), substr(said, -40) from log where row >= ? and kind in ('reply', 'bash', 'ask', 'done') order by row", (low,)).fetchall()
  for row, at, kind, by, said, tail in rows:
    if kind == "done":
      key = re.match(r'\["done",\s*"(\w+)"', said)
      if key and key[1] in calls: code = re.search(r",\s*(-?\d+)\],\s*null\]$", tail); runs.append((*calls.pop(key[1]), at, int(code[1]) if code else 0))
      continue
    if by is None or kind == "bash" and by[:5] != "reply": continue  # nobody waits for a command of a kit or a job
    if kind == "reply":  # one that a stop cut has no end of its own
      for one in [one for one in calls if one[:5] == "reply"]: runs.append((*calls.pop(one), at, 0))
    calls["%s%d" % (kind, row)] = (kind, at, whole(db, said, 1, 1200) if kind == "bash" else "")  # what it was fed can be a gigabyte
  if sum(run[0] == "reply" for run in runs) < 8: return
  seen.append(name); runs += [(*one, end, 0) for one in calls.values() if one[0] == "bash" and one[1] > end - 1800]
  live, last, idle = set(), start, collections.Counter()
  for at, way, n in sorted(mark for n, run in enumerate(runs) for mark in ((run[1], 1, n), (run[3], -1, n))):
    kinds = {runs[one][0] for one in live}; part = next((kind for kind in ("reply", "bash", "ask") if kind in kinds), "rest"); spent[part] += at - last
    if part == "bash": idle[max((one for one in live if runs[one][0] == "bash"), key=lambda one: runs[one][1])] += at - last
    last = at; live.add(n) if way > 0 else live.discard(n)
  spent["rest"] += end - last
  waits.extend((idle[n], runs[n][3] - runs[n][1], runs[n][4], words(runs[n][2])) for n in idle)
now = [one for one in those if max(os.path.getmtime(at) for at in (one[1], one[1] + "-wal") if os.path.exists(at)) > start]
each(look, now)
print("%d agents with 8 replies or more in the last %g h: %.1f h a model worked, %.1f h they waited for a command of their own with nothing else to do, %.1f h for the answer of somebody, and %.1f h nothing ran" % (len(seen), hours, *(spent[part] / 3600 for part in ("reply", "bash", "ask", "rest"))))
kinds = collections.defaultdict(list); [kinds[one[3]].append(one) for one in waits]
print("\nWhat they waited for, by the first words of it: hours, how many, the median of its seconds, how many met their time limit")
for kind, ones in sorted(kinds.items(), key=lambda one: -sum(x[0] for x in one[1]))[:20]: print("%6.1f h %5d %6.0f s %4d  %s" % (sum(x[0] for x in ones) / 3600, len(ones), statistics.median(x[1] for x in ones), sum(x[2] == 124 for x in ones), kind))
"""
