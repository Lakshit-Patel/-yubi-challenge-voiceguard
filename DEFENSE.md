# Technical defense study guide

1. Explain the difference between a voice agent (takes actions) and an auditor (checks evidence after actions).
2. Trace core.py from start → consent → verify → disclose → end. Remove consent and predict the exact violation.
3. Explain why verification is reset on consent revocation and why a boolean is not a valid integer amount.
4. Explain deterministic replay, contiguous sequence numbers, per-call isolation and why the digest cannot authenticate the source.
5. Run tests, then add a new edge-case test before changing the implementation. Suggested exercise: a payment after opt-out must fail even with consent and confirmation.
6. Explain why the benchmark is not a real-world precision/recall result. Identify the missing upstream transcript detector, trusted evidence and independent call registry.
7. Explain that 100,000/day averages 1.16/s but traffic arrives in bursts. Discuss long calls, disk I/O and exact percentile memory costs.
8. Explain why the implementation uses no Redis, LLM or microservices: the core task is local deterministic policy validation. Add components only when actual requirements demand them.
9. Practice modifying a policy live and writing a regression test for it.
10. Review and update the AI audit log with a real defect you personally diagnose; do not invent an incident.
