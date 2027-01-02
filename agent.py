"""lessons: fitting_skills() names the skills of this folder, to turn on by skill(name) before a task that needs one, and trend() says whether the work here gets better."""
async def HERE():
  if await fitting_skills(): yield "# Skills that fit this folder and are off\n(fitting := await fitting_skills())"
if "sets_up" not in __builtins__: FIRST = {"fitting": lambda: fitting_skills()}  # for furb 0.5
_SAYS = {"rounds": "Rounds until a person takes a thing", "again": "Things that he came back to, of 100", "repaired": "Commits that a fix followed within six hours, of 100", "minutes": "Minutes until that fix", "grew": "Lines that came, less those that went"}

async def fitting_skills():
  """The skills that fit what lies in this folder and are off."""
  return "skills" in kits and [name for name in await call("look", "lessons", "fitting", [me.cwd]) if name not in me.skills]

def BEFORE():
  return f"""Write down what this work taught, for whoever works here next. Begin with the rule files and skills that you were given: which line was wrong, which was there for nothing, which one did you miss when you needed it? Change that line. Then take what a person corrected or said twice, a cause that was hard to find and a way that failed. Put each into the first of these that can hold it: code in which the mistake has no place, a refusal of one line, a check, the nearest line of the rule file of that folder or of the skill of that task. A text loses at least as much as it wins, and holds no story, date or name. Others write there too, so read a file right before you change it. When nothing is worth a line, write none. It goes with your next commit.{_built()} {settings["also"]}""".strip()

def _built():
  """A question that named none of his functions brought nothing."""
  kept = "".join(text.partition("]")[0] for who, text in transcript if who == "program past")  # it names what stayed at the last cut
  called = collections.Counter(name for _, name in {(who, name) for who, text in transcript if who.startswith("program reply") and repr(who[8:]) not in kept for name in re.findall(r"(?<!def )\b(\w+)\(", text)})
  own = [(name, n, f) for name, n in called.most_common() if n > 7 and re.match(r"reply\d|furb://__main__/", getattr(getattr(f := names.get(name), "__code__", None), "co_filename", ""))][:5]  # all have those of a skill
  return bool(own) * f"""

You built these for yourself, and so many of your replies called them:
{chr(10).join(f"- {name}(), {n}: {(inspect.getdoc(f) or 'no docstring').splitlines()[0][:120]}" for name, n, f in own)}
Would another who works here call one? Move it now into the code file of the skill for its task, in `~/.agents/skills` when it helps everywhere. The head of the `SKILL.md` has to name that file, by `furb: NAME.py` below `metadata:`. Its docstring says what it gives and when to call it. Turn that skill on, `del` yours and call that one, and answer with `pin: await skill("NAME")` beside each line that is pinned now, or both go with your past. When a function there or a verb does it already, use that. Nothing private goes where strangers read."""

async def _look(since, now):
  things = await call("look", "tasks", "tasks", ['"ended"']) if "tasks" in kits else []
  return await call("look", "lessons", "came_back", [me.cwd, things, since, now])

def _table(got):
  cell = lambda n: "" if n is None else n
  return "\n".join(["| | Before | Now |", "|---|--:|--:|", *(f"| {_SAYS[name]} | {cell(was)} | {cell(now)} |" for name, (was, now) in got["numbers"].items() if (was, now) != (None, None))])

async def trend() -> str:
  """Whether the work in this folder gets better, in up to five numbers over the last 100 commits and those before. Say it to a person in one plain sentence, then the table."""
  got = await _look(0, loop.time())
  if not got["lacks"]: return _table(got)
  return f"trend() counts commits, and git says: {got['lacks']}." + f" What people came back to:\n\n{_table(got)}" * any(now is not None for _, now in got["numbers"].values())

async def _watch():
  """One agent of a project is asked once a day at most what came back, since no change shows sooner."""
  while settings["owner"] == me.name:
    await asyncio.sleep(600)
    mine = vars(me).setdefault("lessons", {"since": loop.time() - 600, "next": loop.time() + 3000})  # as a kit loads neither the hour nor what crossed is known
    if (now := loop.time()) < mine["next"]: continue
    mine["next"] = now + 3600
    try: got = await _look(mine["since"], now)
    except Refused as x:
      tell("lessons", f"Nobody sees now what comes back: {x}")
      continue
    if got["lacks"] != mine.get("lacks", ""): mine["lacks"] = got["lacks"]; tell("lessons", f"No repair is counted here, and git says: {got['lacks']}" if got["lacks"] else "Repairs are counted again")
    if len(got["back"]) < settings["came_back"]: continue
    mine["since"], mine["next"] = now, now + 86400
    await ask(str, _work(got), me.name)

def _work(got):
  return "\n".join([f"{len(got['back'])} things came back since you last looked at how the work here is done:", *(f"- {one}" for one in got["back"]), "", _table(got), "", """Repair none of these things: their owners do. Go by the skill improve-work, from its second step on: find the one cause that most of them share, never in an agent, and make one change today. Name by try_change() first what it shall lower.
Answer with the cause and the change in two sentences, or with why nothing is shared."""])

_told = set()  # his last words with each file that a row named since: the past can be cut in between
@on("done")
def _learned(id, value, *_):
  """A person sees in a row, once for each file until he speaks again, that an agent wrote down by itself what others will read. What he asked for is no news, and nobody works in a copy below /tmp."""
  if id[:5] != "write" or not value or value[0].startswith("/tmp/") or not re.search(r"(AGENTS|CLAUDE|SKILL)(\.local)?\.md$", value[0]): return
  asked = next((text for who, text in reversed(history) if who[:1] == "@"), "").lower()
  if (asked, value[0]) in _told or re.search(r"\bskill|\b(agents|claude)\b.{0,6}\.md", asked): return
  _told.add((asked, value[0])); tell("lessons", f"Learned: the next one reads it in {'/'.join(value[0].split('/')[-2:])}")

start(_watch)
