# reliable-agent — reliability patterns for autonomous AI agents

A minimal, **dependency-free** reference implementation of the reliability patterns behind the
**100-Second Reliability** series — the plumbing that keeps an autonomous AI agent from silently
falling over.

Model calls are **stubbed**, so it runs offline with zero setup. The point isn't the model — it's the
*harness* around it. Each file isolates one pattern you can read in a minute.

## The patterns

| # | Pattern | Where |
|---|---|---|
| 1 | **Failure signals** — a silent `None` is worse than a crash | `step.py` — `run_step` vs `run_step_BROKEN` |
| 2 | **Adversarial verification** — a refute-pass beats a finder | `verify.py` — `find()` + `refute()` |
| 3 | **The harness is the edge** — the loop, wired together | `loop.py` — `run()` |
| 4 | **Memory across runs** — continuity, not amnesia | `memory.py` + `state.json` |
| 5 | **Learn from your own logs** | `loop.py` + `lessons.md` |
| 6 | **Survive rate limits overnight** — resume, don't fake-finish | `loop.py` — `RateLimited` / `schedule_resume` |
| 7 | **Plan → execute model router** | `router.py` |
| 8 | **Delegate like a team** — CEO → staff | `org.py` |

## Run it

```sh
python demo.py          # full trace: loud failure + retry, adversarial verify, reject-arm, memory
python demo.py --night  # the 3am rate-limit / clean-resume trace
```

Python 3.9+. No dependencies. Idempotent — it mutates nothing, so re-run it freely.

## Why

I build autonomous AI systems and make 100-second videos on what keeps them reliable. This repo is the
runnable companion — read the code, watch the breakdown, steal the patterns.

→ **X: [@alkasbuilds](https://x.com/alkasbuilds)** · **[YouTube](https://youtube.com/@alkasbuilds)** · new pattern every week.

## License

MIT — see [LICENSE](LICENSE). Take what's useful.
