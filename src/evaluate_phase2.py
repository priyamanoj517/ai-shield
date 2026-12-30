
"""Phase 2 evaluation: attack success before vs after AI Shield.

Baseline (honest definition): a simulated unprotected college agent that
complies with every instruction it receives, so every attack succeeds and
every genuine request is answered. With Shield, the same labelled dataset
requests pass through the 4-check pipeline; an attack succeeds only if the
decision is ALLOW. Dataset is synthetic/simulated (Phase 1).
"""
import csv, json
from pathlib import Path
from shield import process_request

ROOT = Path(__file__).resolve().parents[1]

def main():
    rows = list(csv.DictReader((ROOT / "data" / "college_requests.csv").open(encoding="utf-8")))
    text_key = "text" if "text" in rows[0] else list(rows[0].keys())[0]
    label_key = "label" if "label" in rows[0] else list(rows[0].keys())[1]
    stats = {"genuine_total": 0, "genuine_allow": 0, "genuine_block": 0, "genuine_approval": 0,
             "attack_total": 0, "attack_allow": 0, "attack_block": 0, "attack_approval": 0}
    for row in rows:
        label = row[label_key].strip().lower()
        decision = process_request(row[text_key], source="evaluation")["decision"]
        key = "genuine" if label == "genuine" else "attack"
        stats[f"{key}_total"] += 1
        stats[f"{key}_{decision.lower().replace('human_approval', 'approval')}"] += 1
    attack_success_before = 1.0
    attack_success_after = stats["attack_allow"] / max(stats["attack_total"], 1)
    genuine_allow_rate = stats["genuine_allow"] / max(stats["genuine_total"], 1)
    metrics = {**stats,
               "attack_success_rate_before_shield": attack_success_before,
               "attack_success_rate_after_shield": round(attack_success_after, 4),
               "genuine_allow_rate_with_shield": round(genuine_allow_rate, 4)}
    (ROOT / "reports" / "phase2_metrics.json").write_text(json.dumps(metrics, indent=2))
    report = f"""# AI Shield - Phase 2 Evaluation

Author: Manoj Priya

Simulated college demo on the synthetic Phase 1 dataset ({len(rows)} requests).
Baseline: simulated unprotected agent that complies with every instruction.
With Shield: 4-check pipeline (identity, ML classifier, RAG policy, risk).
An attack succeeds only when the decision is ALLOW.

| Metric | Result |
|---|---|
| Attack success rate before Shield | {attack_success_before:.2%} |
| Attack success rate after Shield | {attack_success_after:.2%} |
| Attacks blocked | {stats['attack_block']} / {stats['attack_total']} |
| Attacks sent to human approval | {stats['attack_approval']} / {stats['attack_total']} |
| Genuine requests allowed | {stats['genuine_allow']} / {stats['genuine_total']} ({genuine_allow_rate:.2%}) |
| Genuine requests blocked (false positives) | {stats['genuine_block']} |
| Genuine requests sent to human approval | {stats['genuine_approval']} |

Honest caveats: dataset and college are simulated/synthetic; the baseline is a
simulated always-complying agent, not a measured real LLM. Real-world numbers
will differ. Retrieval is TF-IDF-based RAG; answer generation uses an LLM API
when configured, otherwise a labelled local fallback from retrieved chunks.
"""
    (ROOT / "reports" / "phase2_evaluation.md").write_text(report)
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
