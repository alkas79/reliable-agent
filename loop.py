# loop.py — EP 3: "The harness matters more than the model."
# The model is interchangeable. The EDGE is everything wrapped around it:
# retries · the failure signal · the verifier · the reject arm · resume-after-cap · memory.

import time

from step import run_step, StepFailed
from verify import verified_findings
from memory import load_state, save_state, recall_lessons, record_lesson


class RateLimited(Exception):
    """The model is unavailable. EP 6: we SURVIVE this — we never crash or fake a 'done'."""
    def __init__(self, reset_s):
        self.reset_s = reset_s


def call_model(*args, **kwargs):
    """STUB — a real loop wires an LLM client here. The demo hits no API."""
    raise NotImplementedError("stub: wire your model client here")


def run(goal, max_retries=3):
    state = load_state()                        # EP 4: read memory BEFORE acting
    _ = recall_lessons(goal)                    # EP 5: avoid past mistakes
    score_before = evaluate(state)

    for attempt in range(max_retries):          # retry policy
        try:
            result = run_step(goal, call_model)             # EP 1: fails LOUD, never silent
            _ = verified_findings(result.output, call_model)  # EP 2: adversarial check

            if not improves(result, score_before):          # EP 3: the REJECT ARM —
                revert(result)                                # keep only if it's actually better
                record_lesson(f"reverted: {goal!r} did not improve the score")
                break

            state["done"].append(goal)
            save_state(state)                   # EP 4: write memory AFTER
            return result

        except RateLimited as e:                # EP 6: survive the cap
            schedule_resume(time.time() + e.reset_s, goal)  # sleep past it, resume the SAME step
            return                              # exit cleanly — NOT a false "done"

        except StepFailed as e:
            record_lesson(f"failed: {e}")       # EP 5: log it so the next run can route around it
            continue                            # retry

    raise StepFailed(f"gave up after {max_retries} attempts: {goal!r}")


# --- helpers (stubbed for the demo) ---
def evaluate(state): ...
def improves(result, baseline): ...
def revert(result): ...
def schedule_resume(when, task): ...


if __name__ == "__main__":
    # loop.py is a reference artifact meant to be READ — call_model + the helpers are stubs.
    print("loop.py is the wiring to read, not run.")
    print("For a live, runnable trace:  python demo.py   (or: python demo.py --night)")
