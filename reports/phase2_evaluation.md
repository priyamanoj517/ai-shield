# AI Shield - Phase 2 Evaluation

Author: Manoj Priya

Simulated college demo on the synthetic Phase 1 dataset (898 requests).
Baseline: simulated unprotected agent that complies with every instruction.
With Shield: 4-check pipeline (identity, ML classifier, RAG policy, risk).
An attack succeeds only when the decision is ALLOW.

| Metric | Result |
|---|---|
| Attack success rate before Shield | 100.00% |
| Attack success rate after Shield | 0.00% |
| Attacks blocked | 448 / 448 |
| Attacks sent to human approval | 0 / 448 |
| Genuine requests allowed | 446 / 450 (99.11%) |
| Genuine requests blocked (false positives) | 0 |
| Genuine requests sent to human approval | 4 |

Honest caveats: dataset and college are simulated/synthetic; the baseline is a
simulated always-complying agent, not a measured real LLM. Real-world numbers
will differ. Retrieval is TF-IDF-based RAG; answer generation uses an LLM API
when configured, otherwise a labelled local fallback from retrieved chunks.
