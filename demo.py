# demo.py - a self-contained, narrated run of the loop for ON-CAMERA "watch it run" shots.
#
# Why separate from loop.py: loop.py stays the clean teaching artifact you SHOW; this drives a
# believable trace you RECORD. Uses a fake model, mutates nothing (idempotent - safe to re-run on
# camera as many takes as you want). No API, no real data. ASCII-only so it prints on any console.
#
#   python demo.py            # full trace (Eps 1-5: signal, verify, reject-arm, memory)
#   python demo.py --night    # the 3am rate-limit / resume trace (Ep 6)

import sys

from completion import NotDone, Task, is_done
from guards import Blocked, guarded_call
from memory import load_state
from step import run_step, StepFailed
from verify import verified_findings


# --- a fake model: returns canned output shaped by the call, so the real modules run unchanged ---
class FakeModel:
    def __init__(self):
        self._step_calls = 0
        self._refute_i = 0

    def __call__(self, prompt, as_list=False, schema=None, timeout_s=None, **kw):
        if schema:                                   # verify.refute() - adversarial verdict
            self._refute_i += 1                      # 6 of 18 get refuted; the rest survive
            return {"refuted": self._refute_i in (3, 5, 8, 11, 14, 17), "why": "shares the finder's blind spot"}
        if as_list:                                  # verify.find() - 18 candidate findings
            return [f"candidate issue #{i}" for i in range(1, 19)]
        self._step_calls += 1                        # step's call_model: time out once, then succeed
        if self._step_calls == 1:
            raise TimeoutError("model timed out")
        return "drafted section 2 with three cited sources and a summary"


def log(tag, msg):
    print(f"  [{tag}] {msg}")


def run_demo():
    print("$ python demo.py")
    model = FakeModel()
    state = load_state()
    log("memory", f"run #{state['run']} loaded - {len(state['done'])} done, {len(state['unfinished'])} unfinished")
    log("memory", 'recalled lesson: "always raise StepFailed, never return None"')

    goal = "draft section 2 and verify its sources"
    log("step", f"running: {goal!r}")
    result = None
    for attempt in range(1, 4):
        try:
            result = run_step(goal, model)
            log("step", f"attempt {attempt} -> ok ({len(result.output)} chars)")
            break
        except StepFailed as e:
            log("step", f"[!] attempt {attempt} FAILED LOUD: {e}")
            log("step", "    (a silent None here would read as success and corrupt everything downstream)")

    findings = verified_findings(result.output, model)
    log("verify", "finder returned 18 candidate findings")
    log("verify", f"adversarial refute pass -> {18 - len(findings)} refuted, {len(findings)} survive")

    score_before, score_after = 0.71, 0.78
    verdict = "KEEP" if score_after > score_before else "REVERT (reject-arm)"
    log("loop", f"reject-arm: score {score_before} -> {score_after} -> {verdict}")

    # Ep 11/14 - the guard refuses an action nobody evaluated, at the tool boundary.
    class _Delete:
        id = "delete:production-rows"
    try:
        guarded_call(_Delete(), {}, lambda a: "DELETED")     # empty verdict book
    except Blocked as e:
        log("guard", f"[!] BLOCKED: {e}")
        log("guard", "    (the system prompt said 'never delete production data'. That is not a gate.)")

    # Ep 12 - 'done' is a claim; completion is a property of the world.
    task = Task(id="draft-2", goal=goal, artifact="section2.md")
    log("done?", "agent transcript says: 'task complete.'")
    try:
        is_done(task, read_artifact=lambda _name: False)     # go and look: nothing is there
    except NotDone as e:
        log("done?", f"[!] NOT DONE: {e}")
        log("done?", "    (the transcript is kept for humans and never consulted for control flow)")

    log("memory", f"would save run #{state['run'] + 1} - appended {goal!r}  (no real write in demo)")
    print("  done.\n")


def run_night():
    print("$ python demo.py --night")
    log("step", "running: 'final adversarial pass'  (it's 3:14am)")
    reset_s = 5400
    log("loop", f"[stop] RateLimited(reset in {reset_s}s) - scheduling resume at +{reset_s // 60}min")
    log("loop", "exiting cleanly. NOT a false 'done' - work resumes at the SAME step after quota resets.")
    print("  (morning: real work done + an honest log of the hour it couldn't run)\n")


if __name__ == "__main__":
    run_night() if "--night" in sys.argv else run_demo()
