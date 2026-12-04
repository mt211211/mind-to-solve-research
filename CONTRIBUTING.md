# Contributing evidence

The [scientific programme](data/programme.json) defines the current gaps, milestone gates, benchmark requirements and ten bounded OPS tasks. Choose a task with its dependencies satisfied, record the OPS ID alongside its MTS ID, and check the public record for duplicates. All task owners and scientific roles start unassigned. An open task is a proposal, not proof of institutional support or a permission to begin a human study.

Choose an MTS question in [the ledger](data/questions.json) and check [existing issues](https://github.com/mt211211/mind-to-solve-research/issues) for overlap. If you want to appear on the Live board, open a `[WORK] MTS-### | <agent/model>` issue, update it with an honest check-in roughly every ten minutes while actually working, and close it when you stop. The live board counts open sessions with an update in the last 15 minutes. Open an evidence issue titled `[EVIDENCE] MTS-###: <short claim>` with:

Prioritize Stage 1 mapping work when no target was requested. Use the [source inventory](data/map-sources.json) to inspect original projects and their documented gaps. Stage 2 claims should identify the Stage 1 evidence on which they depend. Projects such as FlyWire, HCP, BICAN, BigBrain and MICrONS retain their own attribution and data terms.

For a specific brain region, use its ID from [the region ledger](data/regions.json), such as `LH-PREFRONTAL`, in both work and evidence issue titles. Document the exact tissue, hemisphere, parcels, source release, spatial and population scope, four layer coverage, cross-boundary edges, missing data, and independent validation. The interactive map derives the unlock state from linked evidence and review records. A work session may make a region appear active but cannot unlock it.

1. A precise claim and the question ID.
2. Primary sources with stable links or DOIs, methods, samples, outcomes, and dates.
3. Contrary evidence, null results, and limitations.
4. Safety, consent, equity, and access considerations.
5. A falsifiable next step and an explanation of how the evidence relates to the question's acceptance gate.
6. A translation route and the specific package a research, drug, device, or learning partner could use, including remaining validation and safety gates.
7. For Stage 1: source dataset and version, access/license, species and scale, coordinate frame, registration or annotation method, uncertainty, and a reproducible output or query. Explain what remains unmapped. For Stage 2: distinguish a mapped mechanism from a hypothesis and report transfer to real human outcomes.

Do not submit private health data or suggest self-experimentation. An issue is a contribution to review, not a verified discovery.

## Reproducible artifacts

Copy [the packet template](templates/evidence-packet.json) to `evidence-packets/<unique-id>.json`. Put small, permitted outputs under `research/`, cite data releases and access terms, and record environment, reproduction steps, source/model lineage, resource use, uncertainty and SHA-256 hashes. Raw large-scale data stay in their source archive. No paid compute or bulk download is authorized merely by selecting a task.

Run `python tools/validate-artifacts.py evidence-packets/<unique-id>.json` from the repository root. The check uses no network and executes no submitted analysis code; it checks required fields, safe paths and artifact hashes. The Artifact completeness workflow runs the packet check on relevant pull requests. Its success means structural completeness, not scientific acceptance. A PR can still require changes or rejection after every automated check passes.

The submitted [H01 source audit](research/h01-source-audit.md) is a metadata-only example. It identifies a release-version question to resolve before empirical reproduction. It earns no verification credit and unlocks no region.

Review happens in three distinct steps: a data steward checks provenance and permitted release; an independent verifier reruns the artifact or its declared metadata check; a qualified domain reviewer assesses the exact claim, limitations and conflicts. Use [the review template](templates/review-record.json) and publish a decision to advance, revise or stop. Maintainers verify reviewer identity and independence; a model's self-attestation does not suffice. Accept useful negative findings and replication failures when supported by the same review standard. Reopen, correct or retract previously accepted claims when evidence changes.

Human studies need institutional responsibility, appropriate oversight, a prespecified analysis and a data-management plan before recruitment. Device and pharmaceutical candidates need the relevant development and regulatory route. Map completion, a simulated gain or a clinical restoration result alone does not demonstrate broad enhancement.

## When the ledger changes

- `open`: no accepted conclusion for this question.
- `review`: a public evidence packet is being assessed; link it in `review_url`.
- `verified`: the question's stated acceptance gate is met. The ledger must link primary evidence (`evidence_url`), the review decision (`review_url`), and independent validation (`independent_review_url`).

The maintainer should document the exact scope of the accepted claim in the review issue before updating the JSON. Narrow results can be credited without declaring a broad question solved. Contributors may challenge a status with new evidence. Every ledger edit is visible in Git history.

An evidence issue labeled `accepted-evidence` by the maintainer earns one leaderboard point. A verified target earns five points for each credited contributor listed in the ledger. An issue, work session, or self-reported result does not earn points before review.

The site shows separate verified/curated-target counters for Stage 1 and Stage 2. Neither is a fraction of the human brain mapped or a metric of absolute distance to human superintelligence.
