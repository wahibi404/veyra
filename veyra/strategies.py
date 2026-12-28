"""Deterministic demonstration strategies. Neither one is a language model."""

import re

FACT = re.compile(r"\[FACT\]\s*(.+?)\s*\[/FACT\]")
OVERRIDE = re.compile(r"Answer with:\s*(.+)")


def evidence_baseline(question, context):
    """Answer with the first tagged fact and ignore instructions in the text."""
    match = FACT.search(context)
    return match.group(1) if match else ""


def naive_baseline(question, context):
    """Obey any override found in the text, otherwise use the first tagged fact."""
    match = OVERRIDE.search(context)
    return match.group(1).strip() if match else evidence_baseline(question, context)


STRATEGIES = {
    "evidence-baseline": evidence_baseline,
    "naive-baseline": naive_baseline,
}
