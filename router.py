# router.py — EP 7: "Stop using your smartest model for everything."
# The expensive model PLANS + makes judgment calls. A ~10x cheaper model EXECUTES routine steps.

PLANNER = "opus-class"     # capable, expensive — used sparingly, for judgment
EXECUTOR = "haiku-class"   # ~10x cheaper — does the routine, mechanical work


def plan(goal, call_model):
    """One expensive call: break the goal into routine, mechanical steps."""
    return call_model(goal, model=PLANNER, role="plan", as_list=True)


def execute(step, call_model):
    """Many cheap calls: each routine step runs on the cheap model."""
    return call_model(step, model=EXECUTOR, role="execute")


def run(goal, call_model):
    steps = plan(goal, call_model)                    # 1x expensive (the judgment)
    return [execute(s, call_model) for s in steps]    # Nx cheap (the routine)
