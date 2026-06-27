# verify.py — EP 2: "In agent systems the verifier matters more than the finder."
# A finder is cheap and confident. Trust nothing until a SECOND, adversarial pass tries to kill it.


def find(artifact, call_model):
    """Generator pass: returns candidate findings (bugs, claims, risks). Cheap. Often wrong."""
    return call_model(f"List the issues in:\n{artifact}", as_list=True)


def refute(finding, artifact, call_model):
    """Adversarial pass: a SEPARATE agent whose only job is to destroy the finding.
    Default verdict is refuted=True — a finding must SURVIVE the attack to count as real."""
    return call_model(
        "Try to refute this finding. Default to refuted=True unless it clearly holds up.\n"
        f"Finding: {finding}\nContext: {artifact}",
        schema={"refuted": bool, "why": str},
    )


def verified_findings(artifact, call_model):
    survivors = []
    for f in find(artifact, call_model):
        if not refute(f, artifact, call_model)["refuted"]:
            survivors.append(f)          # survived the adversary → real
    return survivors                     # demo: 18 found, 6 refuted, 12 survive
