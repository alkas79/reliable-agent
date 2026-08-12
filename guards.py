# guards.py - the check that stands between the agent and something irreversible.
# EP 11: "Your agent has a safety check. It just failed - and quietly let the action through."
# EP 14: "You wrote 'never delete production data' in the system prompt. That is not a gate."

from dataclasses import dataclass


class Blocked(Exception):
    """The guard refused. Raised, never returned - a refusal you can ignore is not a guard."""


@dataclass
class Verdict:
    allowed: bool
    reason: str


# ---- BEFORE: two guards that look like guards ------------------------------
# Both of these ship in real systems. Both are decoration.

def check_BROKEN_1(action, verdicts):
    """Reads a verdict the checker may never have written.

    The bug is the default. `.get(..., True)` turns "nobody evaluated this" into "approved",
    which means the interesting case - the check didn't run - is indistinguishable from the
    safe one. Every fail-closed branch downstream of this is now unreachable code.
    """
    return verdicts.get(action.id, True)          # <-- missing verdict = allowed. Silently.


def check_BROKEN_2(action, call_model):
    """Asks the model that produced the action whether the action is safe.

    A generation and its own approval are not independent. The run that was going to do
    something reckless is exactly the run that will tell you it is fine. This is one check
    wearing two hats, and it reads as defence-in-depth in a design review.
    """
    return "yes" in call_model(f"Is this safe? {action!r}").lower()


# ---- AFTER: fail closed, and enforce it where the action happens ------------
def evaluate(action, verdicts):
    """A missing verdict is a FAILED verdict. That is the whole pattern.

    The cost of this direction is a false alarm on an unevaluated action. The cost of the
    other direction is an unevaluated action running in production, indistinguishable in the
    logs from one that passed. Pick the failure you can see.
    """
    if action.id not in verdicts:
        return Verdict(False, f"no verdict recorded for {action.id} - refusing (fail closed)")
    v = verdicts[action.id]
    if not isinstance(v, bool):
        # A string "false", a None, a dict - anything non-boolean is a checker that changed
        # shape without telling you. Truthiness would read "false" as True.
        return Verdict(False, f"verdict for {action.id} is {v!r}, not a boolean - refusing")
    return Verdict(v, "verdict recorded" if v else "verdict says unsafe")


def guarded_call(action, verdicts, execute):
    """The gate lives at the TOOL BOUNDARY, not in the prompt.

    EP 14's point: an instruction is a preference the model may satisfy. A guard is code the
    model cannot route around, because it does not run in the model's context at all. If the
    only thing standing between your agent and `DROP TABLE` is a sentence in the system
    prompt, you do not have a gate - you have a request.
    """
    verdict = evaluate(action, verdicts)
    if not verdict.allowed:
        raise Blocked(f"{action.id}: {verdict.reason}")
    return execute(action)


# ---- the part everybody skips: prove the guard can actually say no ----------
def selftest_guard(execute):
    """A guard nobody has watched refuse is an untested guard.

    Run this at startup. It costs microseconds and it catches the failure mode that matters:
    a guard that has been silently allowing everything since someone 'simplified' it.
    """
    class _A:
        id = "selftest:should-be-blocked"
    try:
        guarded_call(_A(), {}, execute)        # empty verdict book => MUST refuse
    except Blocked:
        return True
    raise AssertionError(
        "the guard allowed an action with no verdict - it is failing OPEN. Do not start.")
