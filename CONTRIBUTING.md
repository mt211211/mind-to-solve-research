# Contributing evidence

The final objective is defined in [MTS-ENDPOINT-001](data/endpoint.json): durable, broad, autonomous cognitive improvement retained after an intervention ends, with the long-term ambition of exceeding present unassisted human capability. Ongoing drug effects, active devices and external AI belong to assisted or intermediate outcomes. Investigators must define mechanism-appropriate cessation, multiple follow-ups, meaningful effect thresholds, safety and independent replication. The movie is an inspiration, not an efficacy standard.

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

## Working research tools

Open [the workbench](workbench.html) to build one of five draft records: a region/layer mapping manifest, controlled-study protocol, development handoff dossier, independent review or resource/cost record. Forms validate required structure, show bounded coverage or budget arithmetic where appropriate, and download JSON. Nothing is saved or submitted until you act. Do not enter private participant data or credentials. The public-submission link prepares a GitHub issue; attach the downloaded record and artifacts before submitting.

For a repository contribution, add the exported JSON under `records/<record_id>.json`. Run `python tools/validate-research.py records/<record_id>.json`, then `python tools/export-research.py`. Commit the record and generated `data/research-registry.json`; the development checkout uses `dist/data/research-registry.json`. Export lists drafts only and does not change any region or question status. CI checks that the registry matches the committed records.

Region unlocking remains a separate scientific decision. Data stewards verify source rights and scope; independent verifiers reproduce artifacts; domain reviewers assess biology and claim limits. Maintainers verify reviewer competence and independence before updating the versioned evidence ledger. A matching author/reviewer name, unsubstantiated partner commitment, or a changed `review_status` cannot pass draft checks. Identity and research integrity still require human review.

### Prediction harness

Run `python tools/run-prediction.py --demo --out research/prediction-demo.json` for a deterministic synthetic example. It compares an autoregressive baseline, a connectome-constrained fit, a permuted-connectome control and an unconstrained linear model on held-out sessions. Synthetic gains are expected from the generator and have no biological interpretation.

For permitted data, complete `templates/prediction-config.json` and use `--config`. The small CSV must have `session,time,x0,...,u0,...` columns, a shared regular sampling interval and explicit disjoint train/test sessions. Each `u` is the known additive drive at the source time; all models get the same drive information. Pin the weights, source release, specimen scope, access terms and split rationale. The pilot rejects non-finite values, overlapping sessions and irregular sampling. Separate sessions do not prove separate people; an expert must assess leakage, model suitability and any real-data interpretation.

### Endpoint and study boundaries

Protocol exports are drafts even when all fields are filled. No recruitment, cessation, treatment or experiment is authorized by the workbench. Institutional responsibility, appropriate oversight, preregistration, resources and any applicable authorization are prerequisites to a human study. Dossier route and readiness fields describe the author's claim for review; they do not establish approval or efficacy. Role links prepare public applications and do not appoint reviewers.

### Evidence packets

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
