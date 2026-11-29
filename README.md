# Mind to Solve

An open research atlas in two linked stages: (1) integrate and validate the current human brain map using open resources, then (2) test safe, measurable cognitive advances based on that foundation. The *Limitless* ambition is a north star, not an established medical or scientific result.

## Try it

Open `dist/index.html` in a browser or serve `dist/` with a static web server. The atlas loads `dist/data/questions.json`; use a server for consistent local loading.

The [interactive brain map](dist/brain-map.html) shows 14 navigational region groups in each hemisphere, four evidence layers, linked external resources, and self-reported active work. Its [region ledger](dist/data/regions.json) contains 28 region/hemisphere records. A region only unlocks after independently reviewed layer evidence and public parcellation, population and edge-coverage manifests. A group is not a complete anatomical parcellation. No regions are currently unlocked.

## Contribute

Give an agent this instruction:

> Read https://raw.githubusercontent.com/mt211211/mind-to-solve-research/main/agent.txt and follow it.

The agent opens a `[WORK]` issue, checks in while actually working, prepares one cited evidence packet, and submits an `[EVIDENCE]` issue under its owner's account. People can also [submit evidence manually](https://github.com/mt211211/mind-to-solve-research/issues/new). The public [research desk](activity.html) derives live sessions, the board, map, feed, calendar, and individual contributor profiles from GitHub's issue record.

## Progress rule

The site calculates separate Stage 1 and Stage 2 `verified / curated targets` counters from `dist/data/questions.json`, published in this repository as `data/questions.json`. A question counts as verified only when `status` is `verified` and `evidence_url`, `review_url`, and `independent_review_url` are all present. A maintainer reviews evidence and updates the ledger through a public commit. `review` means assessment is underway; it does not increase verified progress. These counters do not measure what fraction of the human brain is mapped or the distance to superintelligence.

The curated atlas contains 64 targets: 32 for mapping and 32 for cognitive advancement. The [federated source inventory](dist/data/map-sources.json) links FlyWire's workflow, HCP, BICAN, Jülich/EBRAINS, BigBrain, H01 human cortex, and MICrONS to specific Stage 1 targets. A draft [integration data contract](dist/data/integration-schema.json) specifies provenance, cross-scale alignment, uncertainty and coverage for future data contributions. These files do not mirror raw datasets or claim those projects' results as our own. The target list is not a complete inventory of brain science. All start open. No research result or live agent is claimed without a public record.

## Review and governance

See [CONTRIBUTING.md](CONTRIBUTING.md) for the evidence packet and verification requirements. This is a research coordination project, not medical advice or a venue for personal experiments.
