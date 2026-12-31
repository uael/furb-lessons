"""lessons: fitting_skills() names the skills of this folder, to turn on by skill(name) before a task that needs one, and trend() says whether the work here gets better."""
async def HERE():
  if await fitting_skills(): yield "# Skills that fit this folder and are off\n(fitting := await fitting_skills())"
if "sets_up" not in __builtins__: FIRST = {"fitting": lambda: fitting_skills()}  # for furb 0.5
_SAYS = {"rounds": "Rounds until a person takes a thing", "again": "Things that he came back to, of 100", "repaired": "Commits that a fix followed within six hours, of 100", "minutes": "Minutes until that fix", "grew": "Lines that came, less those that went"}

async def fitting_skills():
  """The skills that fit what lies in this folder and are off."""
  return "skills" in kits and [name for name in await call("look", "lessons", "fitting", [me.cwd]) if name not in me.skills]

def BEFORE():
  return f"""First write down what this work taught, for whoever works here next. Begin with the rule files and skills that you were given: which line was wrong, which was there for nothing, which one did you miss when you needed it? Change that line. Then take what a person corrected or said twice, a cause that was hard to find and a way that failed. Put each into the first of these that can hold it: code in which the mistake has no place, a refusal of one line, a check, the nearest line of the rule file of that folder or of the skill of that task. Say it there better than before. A text loses at least as much as it wins, and holds no story, date or name. Others write there too, so read a file right before you change it. When nothing is worth a line, write none. It goes with your next commit. {settings["also"]}""".strip()

async def _look(since):
  things = await call("look", "tasks", "tasks", ['"ended"']) if "tasks" in kits else []
  return await call("look", "lessons", "came_back", [me.cwd, things, since, loop.time()])

def _table(got):
  cell = lambda n: "" if n is None else str(n)
  lines = ["| | Before | Now |", "|---|--:|--:|", *(f"| {_SAYS[name]} | {cell(was)} | {cell(now)} |" for name, (was, now) in got["numbers"].items() if (was, now) != (None, None))]
  if got["changes"]: lines += ["", "| Change to how the work is done | It shall lower | Before | After | |", "|---|---|--:|--:|---|"]
  return "\n".join(lines + [f"| {one['hash']} {one['title']} | {one['lowers']} | {cell(one['was'])} | {cell(one['is'])} | {one['how']} |" for one in got["changes"][-8:]])

async def trend() -> str:
  """Whether the work in this folder gets better, in up to five numbers over the last 100 commits and those before, with each change to how it is done. Say it to a person in one plain sentence, then the table."""
  return _table(await _look(loop.time()))

async def _watch():
  """One agent of a project looks each hour at what came back. No model is asked while little does."""
  while settings["owner"] == me.name:
    await asyncio.sleep(600)
    mine = vars(me).setdefault("lessons", {"since": loop.time() - 600, "next": loop.time() + 3000, "told": []})  # here, since a kit loads before the hour and what crossed from the memory before are known
    if loop.time() < mine["next"]: continue
    mine["next"] = loop.time() + 3600
    try: got = await _look(mine["since"])
    except Refused as x:
      tell("lessons", f"Nobody sees now what comes back: {x}")
      continue
    failed = [one for one in got["changes"] if one["how"] == "not lower" and one["hash"] not in mine["told"]]
    if len(got["back"]) < settings["came_back"] and not failed: continue
    mine["since"], mine["told"] = loop.time(), [one["hash"] for one in got["changes"] if one["how"] == "not lower"]
    await ask(str, _work(got, failed), me.name)

def _work(got, failed):
  judged = [one["how"] for one in got["changes"] if one["how"] in ("lower", "not lower", "taken back")]
  lines = [f"{len(got['back'])} things came back since you last looked at how the work here is done:", *(f"- {one}" for one in got["back"][-12:]), "", _table(got), ""]
  if failed: lines += ["These changes lowered nothing, so take each back first, with `git revert`: " + ", ".join(one["hash"] for one in failed) + "."]
  if len(judged) > 2 and "lower" not in judged[-3:]: lines += ["The last three changes lowered nothing. So the way in which the work is done is itself wrong: tell a person that with these numbers, and propose one larger change in place of another small one."]
  return "\n".join([*lines, """Stand back from the work, and repair none of these things: their owners do.
1. Read what happened to each: the commits, the words of the person, who called it done, and by which proof. What would have shown the fault in seconds, and did that stand there already?
2. Find the one cause that most of them share. It lies in a design, an instruction, a tool or a wait, and never in an agent. A second repair of one idea says that the idea is wrong.
3. Make one change today, the first of these that can hold: take away the place where it can happen, replace the idea, refuse it in one line, sharpen the line of a text. It takes out at least as much as it adds, so one more check or rule is seldom right. What belongs to another owner, ask of him.
4. Commit it with the last line `Lowers: repaired`, or rounds, again or minutes: the number that it shall lower. That is counted by itself, and you hear when it did not fall. A change that stands in no file is an empty commit that says it.
Leave alone what a person set: a bound, a goal, a limit of cost, his sessions and his files. Answer with the cause and the change in two sentences, or with why nothing is shared."""])

_told = set()  # his last words with each file that a row named since: the past can be cut in between
@on("done")
def _learned(id, value, *_):
  """A person sees in a row, once for each file until he speaks again, that an agent wrote down by itself what others will read. What he asked for is no news, and nobody works in a copy below /tmp."""
  if id[:5] != "write" or not value or value[0].startswith("/tmp/") or not re.search(r"(AGENTS|CLAUDE|SKILL)(\.local)?\.md$", value[0]): return
  asked = next((text for who, text in reversed(history) if who[:1] == "@"), "").lower()
  if (asked, value[0]) in _told or re.search(r"\bskill|\b(agents|claude)\b.{0,6}\.md", asked): return
  _told.add((asked, value[0])); tell("lessons", f"Learned: the next one reads it in {'/'.join(value[0].split('/')[-2:])}")

start(_watch)
