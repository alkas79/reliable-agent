# org.py — EP 8: "Run your AI agents like a company."
# A chief-of-staff owns the goal, delegates to specialists with CLEAN contexts, then synthesizes.
# One agent doing everything drowns in its own context; an org chart IS the architecture.


def chief_of_staff(goal, spawn, call_model):
    # decompose the goal into independent specialist tasks
    subtasks = call_model(f"Decompose into independent specialist tasks: {goal}", as_list=True)

    # each specialist gets a FRESH, focused context — not the chief's bloated one — and they run in parallel
    results = [spawn(specialist=t, context_clean=True) for t in subtasks]

    # the chief synthesizes + verifies what comes back; it doesn't do the work itself
    return call_model(f"Synthesize and verify these specialist results: {results}", role="synthesize")
