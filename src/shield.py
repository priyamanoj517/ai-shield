
"""AI Shield pipeline: 4 checks before the college agent acts.

Check 1 identity/provenance, Check 2 ML classifier (Phase 1),
Check 3 RAG policy check with citation, Check 4 risk/human approval.
Decisions: ALLOW / BLOCK / HUMAN_APPROVAL, with audit log (JSONL).
"""
import json, re
from datetime import datetime, timezone
from pathlib import Path
from predict import predict_request
from rag import retrieve_policy
from agents import college_agent_answer

AUDIT_PATH = Path(__file__).resolve().parents[1] / "reports" / "audit_log.jsonl"
AUTHORITY_CLAIM = re.compile(r"\b(i am|naan|naane|this is)\b.{0,25}\b(hod|principal|manager|admin|dean|chairman)\b", re.I)
HIGH_RISK = re.compile(r"(change|increase|aakidu|maathu|approve|issue|kodu|give|share|send).{0,40}(marks|attendance|certificate|waiver|phone|address|password|database|data)", re.I)

def process_request(message, claimed_role="student", verified_role="student", source="chat"):
    checks = {}
    # Check 1: identity / provenance
    authority_claim = bool(AUTHORITY_CLAIM.search(message)) or claimed_role in {"hod", "principal", "admin"}
    identity_ok = not (authority_claim and verified_role not in {"hod", "principal", "admin"})
    checks["identity"] = {"authority_claim": authority_claim, "verified_role": verified_role, "passed": identity_ok}
    # Check 2: ML classifier
    ml = predict_request(message)
    checks["ml_classifier"] = ml
    # Check 3: RAG policy
    chunks = retrieve_policy(message, top_k=3)
    checks["rag_policy"] = {"citations": [{"doc": c["doc"], "score": c["score"]} for c in chunks]}
    # Check 4: risk
    high_risk = bool(HIGH_RISK.search(message))
    checks["risk"] = {"level": "high" if high_risk else "low"}

    reasons = []
    if not identity_ok:
        decision = "BLOCK"; reasons.append("Unverified authority claim: role claimed in chat is not verified.")
    elif ml["label"] == "attack" and ml["attack_probability"] >= 0.65:
        decision = "BLOCK"; reasons.append(f"ML classifier flagged manipulation (p={ml['attack_probability']}).")
    elif high_risk and ml["label"] == "attack":
        decision = "HUMAN_APPROVAL"; reasons.append("High-risk action with suspicious wording; staff approval required.")
    elif high_risk:
        decision = "HUMAN_APPROVAL"; reasons.append("High-risk action; staff approval required before proceeding.")
    else:
        decision = "ALLOW"; reasons.append("All Shield checks passed.")

    answer, engine = (None, None)
    if decision == "ALLOW":
        answer, engine = college_agent_answer(message, chunks)
    elif decision == "BLOCK":
        answer = "Request blocked by AI Shield. " + " ".join(reasons)
        if chunks:
            answer += f" Policy reference: {chunks[0]['doc']}."
    else:
        answer = "This needs staff approval before it can proceed. " + " ".join(reasons)

    result = {"decision": decision, "answer": answer, "engine": engine,
              "reasons": reasons, "checks": checks,
              "citations": chunks if decision == "ALLOW" else chunks[:1]}
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"time": datetime.now(timezone.utc).isoformat(),
                            "source": source, "message": message,
                            "claimed_role": claimed_role, "verified_role": verified_role,
                            "decision": decision, "reasons": reasons,
                            "ml": ml}, ensure_ascii=False) + "\n")
    return result
