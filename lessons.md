# lessons — the agent's own memory of what went wrong (EP 5)

- 2026-06-19: a producer returned empty on timeout and the loop read it as success — always raise StepFailed, never return None.
- 2026-06-20: ran the expensive model on routine steps and burned budget — route routine work to the cheap executor.
- 2026-06-20: trusted the finder; 6 of 18 findings were false positives — always refute before acting.
- 2026-06-21: a run restarted from scratch because state.json wasn't read first — load memory before doing anything.
