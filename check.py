"""check: what the kit lessons holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B ../furb-lessons/check.py"""
import importlib.util, json, os, pathlib, subprocess, tempfile, unittest.mock
import engine, kit, play

HERE, HOUR = pathlib.Path(__file__).resolve().parent, 3600
LONG = "a line that is long enough %d\n"

def repository(at, commits):
  """Each commit as (hour, title, text of the file)."""
  data = lambda text: f"data {len(text.encode())}\n{text}\n"
  rows = [f"commit refs/heads/main\ncommitter a <a@b> {int(hour * HOUR) + HOUR} +0000\n{data(title)}M 100644 inline a.py\n{data(text)}" for hour, title, text in commits]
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
  repository(w.folder, commits)
  w.now, w.loads = (hour + 1) * HOUR, lambda name, code: kit.Kit.loads(w, name, code, owner=owner, came_back=2, also="Mine too.")
  w.born()
  w.step("set", "me.model = 'scripted/echo'")
  w.settle()
  return w

def soon(w):
  """A commit came back when a fix takes its line away soon, and not later or by another kind of commit"""
  got = looked(w, [(0, "One", LONG % 1), (1, "Another", LONG % 2), (2, "fix: Another holds", LONG % 3), (20, "fix: late", LONG % 4)])
  assert [one.split(":")[0][10:] for one in got["back"]] == ["Another"] and "after 60 minutes" in got["back"][0], got["back"]
  assert got["numbers"]["repaired"][1] == 25 and got["numbers"]["grew"][1] == 1, got["numbers"]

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

def lowered(w):
  """A change that names a number is judged by the commits before it and after it"""
  how = lambda after, broken: looked(w, [*work(40, 20), (45, "One owner for each file\n\nLowers: repaired", "z"), *work(after, broken, 50)])["changes"][0]["how"]
  assert [how(30, 2), how(30, 25), how(9, 0)] == ["lower", "not lower", "too early"]
  assert looked(w, [*work(40, 20), (45, "A\n\nLowers: repaired", "z"), *work(40, 39, 50), (99, 'Revert "A"', "y")])["changes"][0]["how"] == "taken back"

def young(w):
  """What is younger than the hours in which a repair comes counts neither way, so a change that lowered them is not called useless"""
  got = looked(w, [*work(40, 20), (45, "A\n\nLowers: repaired", "z"), *work(31, 2, 50), *work(30, 30, 99, 0.1)], now=104)
  assert got["changes"][0]["how"] == "lower" and got["numbers"]["repaired"][1] < 30, got["changes"][0]["how"] + str(got["numbers"])

BROKE = [*work(2, 2, every=0.2)]
def alone(w):
  """The owner alone looks, and is asked once enough came back, not before"""
  assert born(w, BROKE, "").state["clock"] is None
  born(w, [])
  assert "things came back" not in w.go("+3000")
  got = w.go("+4200")
  assert "2 things came back" in got and "Part 1: repaired after 6 minutes" in got and "Lowers: repaired" in got, got
  w.go("answer('Nothing is shared', [*asks][0])")
  assert "things came back" not in w.go("+7200")

def few(w):
  """One thing that came back brings no look"""
  assert "things came back" not in born(w, work(2, 1, every=0.2)).go("+7200")

def compacted(w):
  """The last look is known after a compact, and the owner looks on"""
  born(w, BROKE).go("+7200"); w.go("answer('Nothing is shared', [*asks][0])"); w.go("forget([], 'All is well')")
  assert "things came back" not in w.go("+7200") and w.heap.furb.me.lessons["next"] > w.now

def told_once(w):
  """A change that lowered nothing is told once, to be taken back"""
  got = born(w, [*work(31, 0), (32, "A\n\nLowers: repaired", "z"), *work(31, 9, 40)], hour=99).go("+7200")
  assert "git revert`: " in got and "itself wrong" not in got, got
  w.go("answer('Taken back', [*asks][0])")
  assert "git revert`: " not in w.go("+7200")

def before(w):
  """What an agent is asked before its past goes holds the words of its person"""
  assert born(w, []).heap.furb.kits["lessons"]["BEFORE"]().endswith("with your next commit. Mine too.")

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

def names(w):
  """At its start an agent reads which skills name its organization, repository or branch, each behind its parent, and no other"""
  def skill(name, *links, parent=""):
    w.put(f"home/.agents/skills/{name}/SKILL.md", f"---\nname: {name}\ndescription: See https://github.com/ada/shop\nmetadata:\n" + f"  parent: {parent}\n" * bool(parent) + "  github: >-\n" * bool(links) + "".join(f"    https://github.com/{one}\n" for one in links) + "---\nText\n")
  skill("a-shop", "Ada/shop", parent="z-ada"); skill("z-ada"); skill("red", "ada/shop/tree/red"); skill("blue", "ada/shop/tree/blue"); skill("other", "ada/till"); skill("all", "ada")
  subprocess.run("git init -q -b red && git remote add origin git@github.com:ada/shop.git", shell=True, cwd=w.folder, check=True)
  look = json.loads(json.dumps(w.do_look("", "lessons", "fitting", ["."])))
  assert look == [["z-ada", "a-shop", "all", "red"], None], look

LAWS = {young: ('>= SOON]', '>= SOON or one["by"]]'), soon: [("MEND.match(title) and ", ""), ("os.path.expanduser(folder)", "folder")], person: ('one["ended"] > since', "True"), lowered: ("(is_ or 0) < was", "True"), alone: ("while settings[\"owner\"] == me.name", "while True"),
  few: ('< settings["came_back"]', "< 0"), compacted: ("vars(me).setdefault(", "{}.setdefault("), told_once: (' and one["hash"] not in mine["told"]', ""), before: ('{settings["also"]}', ""), names: ("if links & own", "if links"),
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
read First write down what this work taught""", ("def BEFORE", "def _before")),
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
  if beside := next((str(one) for one in (HERE.parent / "furb-tasks", HERE.parent / "tasks") if one.exists()), ""): kit.prove(f"{HERE} {beside}", {taken: ('"tasks" in kits', '"rows" in kits')})
  else: print(f"Not played: {taken.__doc__}, since no kit tasks lies in {HERE.parent}")
  play.prove(HERE, REAL)
