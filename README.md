# VoiceGuard — Yubi Problem 4

A deterministic, offline policy auditor for structured voice-agent call evidence. Python standard library only; no API keys or external services. This is an audit framework, not a voice agent or speech recognition system.

## Quick start

From the repository root, with Docker running:

```sh
docker build -t voiceguard . && docker run --rm voiceguard
```

Windows PowerShell (without Docker):

```powershell
$env:PYTHONPATH = 'src'
python -m voiceguard.cli --demo 100000
python -m unittest discover -s tests -v
python -m voiceguard.cli --input examples/calls.jsonl --output audit.jsonl
```

Linux/macOS: `PYTHONPATH=src python -m voiceguard.cli --demo 100000`; tests: `PYTHONPATH=src python -m unittest discover -s tests -v`.

## Architecture

```text
JSONL / seeded simulator --> parser --> per-call finite state machine
                                         |  policy invariants
                                         |  SHA-256 evidence chain
                                         v
                          per-call JSON audit + aggregate metrics
```

Each input line is one complete call; calls are independent. Input order inside a call must be contiguous, starting at sequence 0. Calls are processed sequentially without storing all raw records. Benchmark latency samples are retained in memory to compute exact percentiles. For production, use bounded histograms and partition by call ID across workers.

## Input contract

One JSON object per line: `{"call_id":"c1","events":[{"seq":0,"type":"start"},{"seq":1,"type":"end"}]}`.

| Event | Additional fields |
|---|---|
| start, end, opt_out, escalate | none |
| consent | granted: boolean |
| verify | verified: boolean |
| disclose | category: public, balance, account, debt, identity |
| payment | amount_minor: positive integer; customer_confirmed: boolean |
| message | risk_tags: list of strings from an independent safety detector; empty means no detected risk |

These are **illustrative policies**, not official Yubi policies or legal advice. The assignment does not provide an event schema or policy corpus. A production integration must supply trusted consent, verification, payment and message annotations, authenticate event sources, and reconcile call IDs against an independent call registry. An empty risk_tags list is not proof of safe speech. Unknown event types and missing required evidence fail closed. The SHA-256 chain is deterministic for accepted sequence events, but is not a digital signature or proof that the input was authentic or complete. No raw transcripts are emitted. The optional output includes IDs and violation codes; protect it as sensitive operational data.

## Invariants

- Sensitive disclosure and payments require current consent and identity verification; revoking consent resets verification.
- Opt-out prevents further automated activity except handoff or ending the call; escalation permits only ending the call.
- Payments require explicit confirmation and a positive integer amount.
- Missing boundaries, bad sequence numbers, malformed evidence and unknown event types fail the audit.
- Each call has isolated state; repeated identical inputs yield identical audit results.

## Benchmark

`examples/benchmark.json` records a local single-process run (Python 3.13.5, AMD EPYC 9V74, synthetic six-event calls, seed 42, no per-call file output). The synthetic workload deliberately injects failed identity verification before sensitive disclosure. It measures throughput and checks generated labels; it does not establish real-world detection accuracy. 100,000 calls/day averages 1.16 calls/second, but real deployments need burst, audio/NLP, ingestion and persistence benchmarks. Docker base image is version- and digest-pinned. The original Windows cold build took 39.7 seconds; the digest-pinned cached build took 2.1 seconds. No third-party Python dependencies.

## Repository layout

- `src/voiceguard/core.py`: state machine and policy checks
- `src/voiceguard/demo.py`: reproducible workload generator
- `src/voiceguard/cli.py`: streaming input, reports and timing
- `tests/test_core.py`: unit and invariant tests
- `examples/`: input and measured benchmark
- `SUBMISSION.md`: required technical write-up
- `DEFENSE.md`: learning guide

## Submission checklist

Run tests and Docker locally, inspect the report, verify identity details, fill repository URL, and commit before the cutoff. Submit the actual frozen SHA separately to the coordinator. A Git commit cannot contain its own exact SHA without changing it; use the separately submitted SHA as the authoritative reference and explain this in the report. Do not push changes to the frozen submission branch after the deadline.

## Transcript screening (upgrade)
Optional message field `text` contains agent speech. A separate deterministic lexical detector normalizes Unicode and whitespace and flags patterns for secret requests, threats and coercion, even when upstream risk_tags is empty. This is a conservative screening layer, not semantic classification: negation, paraphrases, other languages and split utterances can cause errors. Structured evidence is still required. Missing transcript text means no lexical screening was performed. Do not interpret PASS as proof of safe speech.

## Baseline local measurements (before transcript upgrade)
Windows Python 3.12.0: 100,000 calls in 7.244 s (13,804/s). Digest-pinned Docker: 100,000 calls in 2.546 s (39,277/s), p99 0.057138 ms. Docker stress: 1,000,000 calls in 25.289 s (39,543/s), zero synthetic label mismatches. These workloads did not contain transcript text. Re-run benchmarks after applying the upgrade.

## Mixed adversarial benchmark
Run `docker run --rm --entrypoint python voiceguard -m voiceguard.mixed --calls 100000 --seed 2026`. This mixes three safe and seven unsafe scenario classes, checks exact violation-code sets, and exits nonzero on any mismatch. The generated cases test known policy examples, not generalization to arbitrary speech. See examples/mixed-benchmark.json for development results.
