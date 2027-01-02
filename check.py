"""check: what the kit lessons holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B ../furb-lessons/check.py"""
import compression.zstd as zstd, importlib.util, json, os, pathlib, re, sqlite3, subprocess, tempfile, time, unittest.mock
import engine, kit, play

HERE, HOUR = pathlib.Path(__file__).resolve().parent, 3600
LONG = "a line that is long enough %d\n"

def repository(at, commits):
  """Each commit as (hour, title, text of a.py or of each path), with no title a note on the one before it."""
  data = lambda text: f"data {len(text.encode())}\n{text}\n"
  rows = [f"commit refs/{'heads/main' if title else 'notes/found'}\ncommitter a <a@b> {int(hour * HOUR) + HOUR} +0000\n{data(title)}" + "".join(f"{f'M 100644 inline {path}' if title else 'N inline refs/heads/main'}\n{data(one)}" for path, one in (text if isinstance(text, dict) else {'a.py': text}).items()) for hour, title, text in commits]
  subprocess.run("git init -q && git symbolic-ref HEAD refs/heads/main && git fast-import --quiet", shell=True, cwd=at, check=True, input="".join(rows).encode())

def looked(w, commits, things=(), since=0, now=999):
  (spec := importlib.util.spec_from_file_location("look", w.kits["lessons"] / "look.py")).loader.exec_module(look := importlib.util.module_from_spec(spec))
  with tempfile.TemporaryDirectory() as at, unittest.mock.patch.dict(os.environ, HOME=at):
    repository(at, commits)
    return look.came_back("~", [*things], since, now * HOUR)  # as an agent can have its folder

def work(many, broken, first=0, every=1.0):
  """A commit each so many hours, each with a line of its own, and a fix behind so many of them."""
  for n in range(many):
    yield first + n * every, f"Part {first + n}", LONG % (first + n)
    if n < broken: yield first + (n + 0.5) * every, f"fix: Part {first + n} holds", ""

def born(w, commits, owner="main", hour=0):
  """The agent begins anew in a repository, at an hour of it, with settings."""
  if commits is not None: repository(w.folder, commits)
  w.now, w.loads = (hour + 1) * HOUR, lambda name, code: kit.Kit.loads(w, name, code, owner=owner, came_back=2, also="Mine too.")
  w.born()
  w.step("set", "me.model = 'scripted/echo'")
  w.settle()
  return w

def nowhere(w):
  """Where no commit can be read trend() says in one line what git says of it"""
  born(w, None)
  def says(why, at="", go="print(await trend())"):
    got = w.go(f"me.cwd = {at or str(w.folder)!r}\n{go}")
    assert why in got and "Refused" not in got and max(map(len, re.findall("trend\\(\\) counts.*", got))) < 3200, got[-900:]
  says("git says: not a git repository")
  subprocess.run(["git", "init", "-q"], cwd=w.folder, check=True)
  says("does not have any commits yet"); says("cannot change to '", "gone/" + "far/" * 2000)  # git itself cuts it
  w.env = {**w.env, "PATH": str(w.folder)}
  says("git says: it is not installed here")

def soon(w):
  """A commit came back when a fix takes its line away soon, and not later or by another kind of commit"""
  got = looked(w, [(0, "One", LONG % 1), (1, "Another", LONG % 2), (2, "fix: Another holds", LONG % 3), (20, "fix: late", LONG % 4)])
  assert [one.split(":")[0][10:] for one in got["back"]] == ["Another"] and "after 60 minutes" in got["back"][0], got["back"]
  assert got["numbers"]["repaired"][1] == 25 and got["numbers"]["grew"][1] == 1, got["numbers"]
  got = looked(w, [(0, "One", LONG % 1), (1, "fix: One holds", LONG % 2), (1, "", "reader"), (2, "fix: It holds", "")])
  assert [one.split(":")[1][:4] for one in got["back"]] == [" One"], got["back"]  # and what mends a find of a reader can come back itself
  assert [len(looked(w, [(0, "One", LONG % 1), (1, "fix: One", "")], (), since * HOUR, since + 1)["back"]) for since in (1, 2, 3)] == [0, 1, 0]  # told once, an hour behind it

def beside(w):
  """A repair of code mends nobody whose page alone it takes along, and one of a page mends who wrote that"""
  first, page = (0, "One", {"a.py": LONG % 1, "a.md": LONG % 2}), {"a.md": ""}
  assert [len(looked(w, [first, (1, "fix: One", text)])["back"]) for text in ({"b.py": "", **page}, page)] == [0, 1]

def person(w):
  """What a person came back to counts, once it is newer than the last look"""
  things = [{"title": title, "state": state, "ended": ended, "from": ["one:1"] * rounds, "again": again} for title, state, ended, rounds, again in (("Red door", "done", 50, 3, 1), ("Old", "done", 5, 1, 2), ("Open", "open", None, 9, 9), ("No more", "dropped", 60, 9, 9))]
  got = looked(w, [(0, "One", "x")], things, 10)
  assert got["back"] == ["Red door: a person came back to it 1 times, after 3 rounds"] and got["numbers"]["rounds"][1] == 2, got

def taken(w):
  """The kit tasks, as it stands beside this one, says how many rounds a thing took and whether a person came back to it"""
  born(w, [(0, "One", "x")])
  for n, word in enumerate(("Paint it", "Not that red", "", "It is pale", "")):
    w.do_look("", "tasks", "change", ["Red door", {"make": True, "state": "open", "want": word, "from": [f"one:{n}"]} if word else {"state": "done", "by": "main"}])
  got = w.go("print(await trend())")
  assert "Rounds until a person takes a thing |  | 3 |" in got and "came back to, of 100 |  | 100 |" in got, got

def young(w):
  """What is younger than the hours in which a repair comes counts neither way"""
  got = looked(w, [*work(40, 2), *work(30, 30, 99, 0.1)], now=104)
  assert got["numbers"]["repaired"][1] < 10, got["numbers"]

BROKE = [*work(2, 2, every=0.2), *work(2, 2, 3, 0.2)]
def alone(w):
  """The owner alone is asked, once enough came back and once a day at most, also behind a cut"""
  assert born(w, BROKE, "").state["clock"] is None
  born(w, [])
  assert "things came back" not in w.go("+3000")
  got = w.go("+4200")
  assert "2 things came back" in got and "Part 1: repaired after 6 minutes" in got and "by try_change() first" in got, got
  w.go("answer('Nothing is shared', [*asks][0])"); w.go("forget([], 'All is well')")
  assert "things came back" not in w.go("+21600")
  assert "2 things came back" in (got := w.go("+72000")), got

def uncounted(w):
  """Where no commit can be read the owner is told so once, and is still asked about what people came back to"""
  born(w, None); told = "No repair is counted here, and git says: not a git repository"
  back = [{"title": f"Door {n}", "state": "done", "ended": w.now + 60, "from": ["one:1"], "again": 1} for n in range(2)]
  w.do_look = lambda id, kit, name, words, real=w.do_look: (back, None) if name == "tasks" else real(id, kit, name, words)
  assert told in (got := w.go("+4200")), got
  w.go("kits['tasks'] = {}"); got = w.go("+3700")
  assert "2 things came back" in got and told not in got, got

def judged(w):
  """A change of how all work is counted again by the kit schedule once its time is over, and the agent wakes when its number is not lower"""
  born(w, [])
  got = w.go("await skill('improve-work')\nprint(await try_change('One build', 'echo 5', 'take it out', 'builds', '1h'))")
  assert "builds is 5 before" in got and "judge_changes" not in w.heap.furb.names, got  # a new memory would lose it there, and the job with it
  assert "This change lowered nothing: One build" in (got := w.go("+3700")), got

def built(w):
  """Before its past goes an agent reads the words of its person, and which of its own functions eight replies called since the last cut, none of a skill"""
  born(w, []).say("Go on")
  asks = lambda: w.heap.furb.kits["lessons"]["BEFORE"]()
  w.go('def puts(t):\n  """Puts texts in."""\nexec(compile("def land(): pass", "skill contribute", "exec"))')
  for _ in range(2):
    for n in range(7): w.go(f"puts('a'), puts('b'), land(), {n}")
    assert "You built" not in asks() and asks().endswith("with your next commit. Mine too.")
    w.go("puts('a'), land()")
    assert "- puts(), 8: Puts texts in.\n" in asks() and "land()" not in asks(), asks()
    w.go("forget([who.split().pop() for who, _ in transcript], 'All is well')"); w.go("1")

def unasked(w):
  """A rule that a person asked for, or one in a copy below /tmp, is not told as learned, and one that the agent wrote by itself is, once for each file until he speaks again"""
  born(w, [])
  row, wrote = "Learned: the next one reads it in", lambda path: w.go(f"await write({path!r}, 'Tests run by unittest')")
  w.say("Go on"); assert f"{row} b/AGENTS.md" in wrote("a/b/AGENTS.md"), w.past()
  assert row not in wrote("a/b/AGENTS.md"), w.past()
  w.say("Go on with it"); assert row in wrote("a/b/AGENTS.md"), w.past()
  w.do_write = lambda id, path, text, *_: ([path, text], None)  # a play writes nothing below /tmp
  assert row not in wrote("/tmp/copy/AGENTS.md"), w.past()
  del w.do_write
  w.say("Write into docs/AGENTS.md how the tests run"); assert row not in wrote("docs/AGENTS.md"), w.past()

def apart(fault=()):
  """A long word and a long command, which a log keeps apart by their digest or packs, are found, and the wait for that command is told by its name. What this Python cannot read is said"""
  own, now, text = {"bash": lambda command, stdin, **_: (command, stdin), "span": lambda: 0}, time.time(), (HERE / "skills/improve-work/logs.py").read_text()
  assert not fault or text.count(fault[0]) == 1, f"no fault is planted: {fault}"
  exec(text.replace(*fault or ("", "")), own)
  with tempfile.TemporaryDirectory() as at:
    os.makedirs(f"{at}/sessions/one")
    with sqlite3.connect(f"{at}/index") as db: db.execute("create table session(id, name, project)"); db.execute("insert into session values ('one', 'core', 'p')")
    with sqlite3.connect(f"{at}/sessions/one/log") as db:
      db.execute("create table log(row integer primary key, at real, kind text, by text, said text)"); db.execute("create table text(sha text primary key, text text)")
      db.execute("create table pack(one, said)"); db.execute("create table packed(sha, pack, at, size)"); db.execute("insert into pack values (1, ?)", (zstd.compress("é the blue door, the green".encode()),)); db.execute("insert into packed values ('c3', 1, 3, 13)")
      db.executemany("insert into text values (?, ?)", [("a1", "x" * 1200 + "\0\nthe red door"), ("b2", "python3 check/doors.py " + "y" * 1200)])
      rows = [row for n in range(0, 16, 2) for row in ((n + 1, now - 900 + n, "reply", "", '["reply"]'), (n + 2, now - 899 + n, "done", "", f'["done","reply{n + 1}",null,null]'))]
      db.executemany("insert into log values (?, ?, ?, ?, ?)", [*rows, (17, now - 800, "say", "reply1", '["say","dx","",{"the text":"a1"}]'), (18, now - 700, "bash", "reply1", '["bash",{"the text":"b2"},""]'), (21, now - 690, "bash", "job1", '["bash","ls",""]'), (19, now - 400, "done", "", '["done","bash18",["",0],null]'), (20, now - 300, "say", "", '["say","","",{"the text":"c3"}]')])
    def says(asked): return subprocess.run(asked[0], shell=True, input=asked[1], env={**os.environ, "FURB_HOME": at, "FURB_PROJECT": "/x/p"}, capture_output=True, text=True)
    got = says(asked := own["search_logs"](r"\bthe (red|blue) door$"))
    assert "2 rows of 1 logs" in got.stdout and "x\0 the red door\n" in got.stdout and "the blue door\n" in got.stdout, got
    got = says((asked[0], "import sys; sys.modules['compression.zstd'] = None\n" + asked[1]))
    assert "1 long texts are left out" in got.stdout and "blue" not in got.stdout, got
    got = says(own["where_time_goes"](1))
    assert re.search("300 s +0  doors.py", got.stdout) and "  ls\n" not in got.stdout, got

def names(w):
  """At its start an agent reads which skills name its organization, repository or branch, each behind its parent, and no other"""
  def skill(name, *links, parent=""):
    w.put(f"home/.agents/skills/{name}/SKILL.md", f"---\nname: {name}\ndescription: See https://github.com/ada/shop\nmetadata:\n" + f"  parent: {parent}\n" * bool(parent) + "  github: >-\n" * bool(links) + "".join(f"    https://github.com/{one}\n" for one in links) + "---\nText\n")
  skill("a-shop", "Ada/shop", parent="z-ada"); skill("z-ada"); skill("red", "ada/shop/tree/red"); skill("blue", "ada/shop/tree/blue"); skill("other", "ada/till"); skill("all", "ada")
  subprocess.run("git init -q -b red && git remote add origin git@github.com:ada/shop.git", shell=True, cwd=w.folder, check=True)
  look = json.loads(json.dumps(w.do_look("", "lessons", "fitting", ["."])))
  assert look == [["z-ada", "a-shop", "all", "red"], None], look

LAWS = {nowhere: [('.removeprefix("fatal: ")', ""), ("except FileNotFoundError", "except ZeroDivisionError")], uncounted: [('got["lacks"] != mine.get("lacks", "")', 'got["lacks"]')], young: ('>= SOON]', '>= SOON or one["by"]]'), soon: [("MEND.match(title) and ", ""), ("not found.strip() and ", ""), (" + 3600 <= now", ""), ("os.path.expanduser(folder)", "folder")], beside: ("not (code and BESIDE.search(path)) and ", ""), person: ('since < one["ended"] <= now', "True"), alone: [("while settings[\"owner\"] == me.name", "while True"), ('< settings["came_back"]', "< 0"), ("vars(me).setdefault(", "{}.setdefault("), ("86400", "3600")],
  built: [('{settings["also"]}', ""), ("n > 7", "n > 6"), ('repr(who[8:]) not in kept', '1'), ("reply\\d|", "skill|reply|")], names: ("if links & own", "if links"),
  unasked: [('value[0].startswith("/tmp/")', "0"), ("or re.search(r\"\\bskill", "or 0 and re.search(r\"\\bskill"), ("(asked, value[0]) in _told or ", "")]}

REAL = {
  "row": ("""lessons window 9 | When an agent recorded what it learned one row says so
model await write("AGENTS.md", "The tests run by unittest")
open
type Go on
key enter
see/20 Learned: the next one reads it in""", ("Learned: ", "")),
  "before": ("""lessons real 9 | Before a compact an agent puts what it learned into the file or skill where the next one looks
open
type Hello
key enter
see heard: Hello
type /compact
key enter
read Write down what this work taught""", ("def BEFORE", "def _before")),
  "better": ("""lessons window 9 | He sees by a few numbers whether the work gets better
$ git init -q; for n in 1 2; do echo "a line that is long enough $n" > a; git add a; GIT_COMMITTER_DATE="$(($(date +%s) - 99999 + n)) +0000" git -c user.name=a -c user.email=a@b.c commit -qm "$([ $n = 2 ] && echo fix: )Part $n"; done
model say(await trend())
open 120x40
type Better?
key enter
see Commits that a fix followed""", ("Commits that a fix followed", "Commits")),
  "names": ("""lessons real 1 | At its start an agent reads which of his skills name its folder
$ mkdir -p ../u/.agents/skills/shop; printf -- '---\\nname: shop\\ndescription: The shop\\nmetadata:\\n  github: https://github.com/ada/shop\\n---\\nText\\n' > ../u/.agents/skills/shop/SKILL.md; git init -q; git remote add origin https://github.com/ada/shop
do {"do": "begin", "folder": "$P", "name": "two"}
do {"do": "say", "in": "two", "text": "Hello"}
read fitting = ['shop']""", ("if await fitting_skills()", "if 0")),
}

if __name__ == "__main__":
  kit.prove(str(HERE), LAWS)
  for name, law, fault, more in ("tasks", taken, ('"tasks" in kits', '"rows" in kits'), ""), ("schedule", judged, ('"verb": verb', '"verb": False'), f" {pathlib.Path(kit.__file__).parents[1]}/kits/skills"):
    if beside := next((str(one) for one in (HERE.parent / f"furb-{name}", HERE.parent / name) if one.exists()), ""): kit.prove(f"{HERE} {beside}{more}", {law: fault})
    else: print(f"Not played: {law.__doc__}, since no kit {name} lies in {HERE.parent}")
  apart()
  for fault in (("flat(json.loads(whole(db, said)))", "whole(db, said)"), ("cast(text as blob)", "text"), ("whole(db, said)))", "said))"), ("[at:at + min(size, most)]", ""), ("lost.add(sha); ", ""), ("whole(db, said, 1, 1200)", "said"), (' and by[:5] != "reply"', " and not by")):  # kit.prove() plants none in the code of a skill
    try: apart(fault)
    except AssertionError as why:
      if "planted" in str(why): raise
    else: raise SystemExit(f"BLIND {apart.__doc__}: {fault}")
  print("holds", apart.__doc__)
  play.prove(HERE, REAL)
