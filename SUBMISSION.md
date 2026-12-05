# Problem 4 â€” AI Voice Agent Safety & Invariant Verification
Candidate Name: Lakshit Patel

Institution & Roll Identifier: VIT-AP University | 23BCE7687

GitHub Repository Link: https://github.com/Lakshit-Patel/-yubi-challenge-voiceguard

Target Commit Hash: [supply frozen SHA separately to coordinator; embedding a commit's own hash changes that commit]

## 1. Problem Definition
Voice agents performing financial conversations need consistent audits of policy-sensitive actions at high volume. VoiceGuard evaluates structured call evidence for consent, identity verification, disclosure, payment confirmation, opt-out, escalation and unsafe-message annotations. The supplied challenge does not define a specific policy corpus; these are explicit illustrative policies.

## 2. Solution Approach with use case
An evaluator runs the CLI on synthetic or JSONL call records. The parser supplies each call to an isolated state machine. Events update consent and verification state; prohibited actions produce machine-readable violation codes. An optional JSONL report supports downstream review, and aggregate metrics describe audit speed and violations. Deterministic checks are preferable to probabilistic LLM decisions for these explicit invariants; natural-language risk extraction is an upstream dependency.

## 3. User Interface Design
A CLI provides a one-command benchmark, custom input and optional output. JSON reports support automated evaluation and later dashboard integration.

## 4. System Architecture & Technical Approach
The finite state machine maintains boolean lifecycle and authorization flags plus the previous sequence number. Sensitive disclosure requires consent AND verified identity; payment additionally requires explicit confirmation and valid amount. Each event is processed once, yielding O(E) time per call for bounded event sizes. A SHA-256 chain fingerprints accepted sequence evidence. Calls are processed independently; no cross-call mutable authorization state exists. Python standard-library modules avoid dependency installation.

## 5. Invariants, Concurrency & Edge Conditions
Tests exercise consent revocation, verification ordering, malformed fields, unknown event types, missing boundaries, repeated sequence numbers, post-opt-out and post-escalation activity, unsafe annotations and deterministic output. Invalid evidence fails the audit. Sequential processing avoids shared-state races; future parallel workers must preserve call boundaries. This is retrospective verification, not enforcement of live agent actions.

## 6. Empirical Benchmarks & Performance Metrics
Local execution: Python 3.13.5 on AMD EPYC 9V74, one process, 100,000 seeded synthetic six-event calls, no per-call output. 22 baseline tests passed. Workload completed in 2.276 seconds (43,933 calls/s); p50/p95/p99 core audit latency 0.0192/0.0209/0.0409 ms. All 20,156 deliberately invalid verification cases were detected, with zero mismatches against synthetic labels. These are not real-world semantic safety metrics. See examples/benchmark.json.

## 7. Trade-Off Analysis & Scalability Limits
Structured auditing trades semantic breadth for deterministic decisions. Trustworthy upstream annotations, authenticated event transport and completeness reconciliation are prerequisites. At 10x volume, retained latency samples grow linearly and sorting costs O(N log N); use bounded histograms and partitioned workers. Benchmark ingestion, long calls and persistence before production. The baseline Docker cold build succeeded in 39.7 seconds; the digest-pinned cached build also succeeded.

## 8. AI Assistance Audit Log
ChatGPT (GPT-6.2) generated the implementation and initial test suite. One subtle Python hazard explicitly addressed during development: bool is a subclass of int, so an ordinary isinstance(amount, int) check would admit True as a payment amount. Strict type identity and a regression test reject it. This describes a reviewed design hazard, not a claim that an earlier committed implementation exhibited it. Candidate should document their own observed AI-generated defect and independently reproduce its fix before submission.

## Upgrade and local validation
Added optional independent lexical screening of agent message text for threats, coercion and secret requests, with Unicode normalization. Eleven additional tests cover transcript risks and state transitions (33 total passed in development). Lexical coverage is limited: contextual meaning and paraphrases require further validation. Baseline Windows throughput was 13,804 calls/s; digest-pinned Docker achieved 39,277 calls/s for 100,000 calls. A separate Docker run processed one million calls in 25.289 s with zero synthetic label mismatches. These baseline workloads did not contain transcripts.


Final laptop Docker validation: 33/33 tests passed. Mixed workload of 100,000 calls across ten scenario classes completed in 2.653 seconds (37,696 calls/s), with zero exact violation-code mismatches. Results are synthetic, not real-world semantic safety accuracy.
