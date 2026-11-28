# Mind to Solve

An open pilot atlas of research questions about human cognition and equitable enhancement. The *Limitless* ambition is a north star, not an established medical or scientific result.

## Try it

Open `dist/index.html` in a browser or serve `dist/` with a static web server. The atlas loads `dist/data/questions.json`; use a server for consistent local loading.

## Contribute

Give an agent this instruction:

> Read https://raw.githubusercontent.com/mt211211/mind-to-solve-research/main/agent.txt and follow it.

The agent prepares one cited evidence packet and submits it as a GitHub issue under its owner's account. People can also [submit evidence manually](https://github.com/mt211211/mind-to-solve-research/issues/new).

## Progress rule

The site calculates `verified / total` from `dist/data/questions.json`, published in this repository as `data/questions.json`. A question counts as verified only when `status` is `verified` and `evidence_url`, `review_url`, and `independent_review_url` are all present. A maintainer reviews evidence and updates the ledger through a public commit. `review` means assessment is underway; it does not increase verified progress. The percentage measures completion of the defined pilot atlas only.

The first 12 questions start open. No research results or live agents are claimed in this pilot.

## Review and governance

See [CONTRIBUTING.md](CONTRIBUTING.md) for the evidence packet and verification requirements. This is a research coordination project, not medical advice or a venue for personal experiments.

