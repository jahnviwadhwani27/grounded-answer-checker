import re

STOP_WORDS = set("a an the and or but if then than to of in on at for from by with about into over after before is are was were be been being can could may might will would should do does did has have had it its this that these those we you your they their he she as very".split())
GENERIC_TERMS = {"customer", "customers", "item", "items", "return", "returns", "returning"}
NEGATIONS = {"not", "no", "never", "cannot", "can't", "won't", "without", "neither"}


def split_claims(text):
    chunks = re.split(r"(?<=[.!?])\s+|\s*;\s*", text.strip())
    claims = []
    for chunk in chunks:
        parts = re.split(r",\s*(?=(?:but|and)\b)|\bbut\b|\bhowever\b", chunk, flags=re.I)
        claims.extend(part.strip(" ,\t\n") for part in parts if part.strip(" ,\t\n"))
    return claims


def _tokens(text):
    return [t.lower() for t in re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower()) if t.lower() not in STOP_WORDS]


def _evidence_tokens(text):
    """Exclude broad topic words that do not establish a policy detail."""
    return set(_tokens(text)) - GENERIC_TERMS


def _negated(text):
    return any(t in NEGATIONS for t in _tokens(text)) or bool(re.search(r"\b(?:is|are|was|were|does|do|did|will|can)\s+not\b", text.lower()))


def _similarity(left, right):
    a, b = _evidence_tokens(left), _evidence_tokens(right)
    return len(a & b) / len(a | b) if a and b else 0.0


def check_answer(reference_text, answer_text):
    if not isinstance(reference_text, str) or not isinstance(answer_text, str):
        raise TypeError("reference_text and answer_text must be strings")
    refs = split_claims(reference_text)
    claims = []
    for claim in split_claims(answer_text):
        claim_tokens = set(_tokens(claim))
        claim_evidence = _evidence_tokens(claim)
        ranked = sorted(((_similarity(claim, ref), ref) for ref in refs), reverse=True)
        score, match = ranked[0] if ranked else (0.0, "")
        reference_tokens = set(_tokens(match))
        reference_evidence = _evidence_tokens(match)
        shared = claim_tokens & reference_tokens
        shared_evidence = claim_evidence & reference_evidence
        # Generic topic overlap alone cannot establish that a policy detail is supported.
        related = len(shared_evidence) >= 2 and score >= 0.16
        opposite = related and _negated(claim) != _negated(match)
        coverage = len(shared_evidence) / len(claim_evidence) if claim_evidence else 0.0
        claim_numbers = set(re.findall(r"\b\d+\b", claim))
        reference_numbers = set(re.findall(r"\b\d+\b", match))
        numbers_conflict = bool(claim_numbers) and claim_numbers != reference_numbers
        claim_terms = set(_tokens(claim))
        qualifiers_conflict = ("used" in claim_terms and "unused" in reference_tokens) or ("unused" in claim_terms and "used" in reference_tokens)
        if opposite:
            verdict, explanation = "CONTRADICTED", f"The reference states the opposite: {match}."
        elif related and not numbers_conflict and not qualifiers_conflict and coverage >= 0.60:
            verdict, explanation = "SUPPORTED", f"Key terms align with the reference: {match}."
        elif related:
            verdict, explanation = "PARTIALLY_SUPPORTED", f"Some details align with {match}, but the full claim is not established."
        else:
            verdict, explanation = "NOT_SUPPORTED", "The reference does not provide enough matching information for this claim."
        claims.append({"claim": claim, "verdict": verdict, "score": round(score, 3), "explanation": explanation})
    verdicts = [c["verdict"] for c in claims]
    if not verdicts or all(v == "NOT_SUPPORTED" for v in verdicts):
        overall = "NOT_SUPPORTED"
    elif all(v == "SUPPORTED" for v in verdicts):
        overall = "SUPPORTED"
    elif all(v == "CONTRADICTED" for v in verdicts):
        overall = "CONTRADICTED"
    else:
        overall = "PARTIALLY_SUPPORTED"
    return {"overall_verdict": overall, "claims": claims}

