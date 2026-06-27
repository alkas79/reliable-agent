# step.py — one unit of work the agent performs.
# EP 1: "Every producer needs a failure signal. A silent nothing is worse than a crash."

from dataclasses import dataclass


class StepFailed(Exception):
    """The loud failure signal. If a step can't do its work, it SAYS so."""


@dataclass
class Result:
    ok: bool
    output: str


# ---- BEFORE: the silent killer (this is the bug — do NOT ship it) -----------
def run_step_BROKEN(task, call_model):
    out = call_model(task)
    if not out:            # model returned nothing, or timed out
        return None        # <-- silent nothing. The caller reads "no result" as "fine".
    return Result(True, out)


# ---- AFTER: the same step, but it can never fail silently -------------------
def run_step(task, call_model, timeout_s=60):
    try:
        out = call_model(task, timeout_s=timeout_s)
    except TimeoutError as e:
        raise StepFailed(f"step timed out after {timeout_s}s: {task!r}") from e
    if not out or not out.strip():
        raise StepFailed(f"step produced empty output: {task!r}")   # loud, not silent
    return Result(ok=True, output=out)
