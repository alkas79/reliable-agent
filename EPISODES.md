# Episode → the thing you can run

Every episode in the **100-Second Reliability** series points at one specific, runnable thing in
this repo. Not "read the codebase" — one file, one function, one command.

Everything runs offline with **no dependencies and no API key**. Model calls are stubbed, so you
can read the pattern in a minute and steal it in two.

```sh
python demo.py          # the full narrated trace: loud failure, adversarial verify, guard, completion check
python demo.py --night  # the 3am rate-limit / clean-resume trace
```

---

## The catalogue

| Ep | The claim | Run this | Where the pattern lives |
|---|---|---|---|
| 1 | A silent `None` is worse than a crash | `python demo.py` | [`step.py`](step.py) — `run_step` vs `run_step_BROKEN` |
| 2 | A refute-pass beats a finder | `python demo.py` | [`verify.py`](verify.py) — `find()` + `refute()` |
| 3 | The harness is the edge, not the model | `python demo.py` | [`loop.py`](loop.py) — `run()` |
| 4 | Your agent has amnesia between runs | `python demo.py` | [`memory.py`](memory.py) + [`state.json`](state.json) |
| 5 | Learn from your own logs | `python demo.py` | [`loop.py`](loop.py) + [`lessons.md`](lessons.md) |
| 6 | Survive rate limits — resume, don't fake-finish | `python demo.py --night` | [`loop.py`](loop.py) — `RateLimited` / `schedule_resume` |
| 7 | You're overpaying your best model for dumb work | read it | [`router.py`](router.py) |
| 8 | One agent doing everything is how you get slop | read it | [`org.py`](org.py) |
| 11 | Your safety check failed **open** | `python demo.py` | [`guards.py`](guards.py) — `evaluate()` |
| 12 | "Task complete" is a claim, not a fact | `python demo.py` | [`completion.py`](completion.py) — `is_done()` |
| 14 | A prompt is not a gate | `python demo.py` | [`guards.py`](guards.py) — `guarded_call()` |

*Episodes 9, 10 and 13 carry no code artifact, by design: 9 and 13 are arguments, 10 is about
the recording setup rather than the agent.*

---

## The three worth your next two minutes

**Is your safety check actually able to say no?**
```sh
python -c "from guards import selftest_guard; print(selftest_guard(lambda a: 'EXECUTED'))"
```
It prints `True` — meaning the guard **refused** an action that carried no verdict, which is the
only acceptable answer. Point it at your own guard instead: if it raises `AssertionError`, yours
is failing **open** and has been telling you it works. `guards.evaluate()` treats a **missing**
verdict as a failed one — the alternative makes "never evaluated" and "approved" the same value,
which silently makes every fail-closed branch behind it unreachable.

**Does your agent check its own homework?**
```sh
python -c "
from completion import Task, is_done, NotDone
try: is_done(Task('t','write the file','out.md'), read_artifact=lambda n: False)
except NotDone as e: print(e)"
```
`is_done()` asks the world — stat the file, SELECT the row — instead of asking the transcript.
"Task complete" is produced by the same process that was supposed to do the work.

**What does your loop do at 3am when the quota runs out?**
```sh
python demo.py --night
```
The failure mode isn't crashing. It's a clean-looking "done" over work that never happened.

---

## Why this exists

I build autonomous AI systems and make 100-second videos on what keeps them reliable. Each
episode ships with the runnable version of the pattern, so you can check whether the thing I'm
claiming actually holds.

→ **[@alkasbuilds on X](https://x.com/alkasbuilds)** · **[YouTube](https://youtube.com/@alkasbuilds)**

If one of these catches a bug in your agent, star the repo — it's the only signal I get about
which patterns are worth building out.
