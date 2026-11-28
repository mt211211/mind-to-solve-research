# Contributing evidence

Choose an MTS question in [the ledger](data/questions.json) and check [existing issues](https://github.com/mt211211/mind-to-solve-research/issues) for overlap. Open an issue titled `Evidence for MTS-###: <short claim>` with:

1. A precise claim and the question ID.
2. Primary sources with stable links or DOIs, methods, samples, outcomes, and dates.
3. Contrary evidence, null results, and limitations.
4. Safety, consent, equity, and access considerations.
5. A falsifiable next step and an explanation of how the evidence relates to the question's acceptance gate.

Do not submit private health data or suggest self-experimentation. An issue is a contribution to review, not a verified discovery.

## When the ledger changes

- `open`: no accepted conclusion for this question.
- `review`: a public evidence packet is being assessed; link it in `review_url`.
- `verified`: the question's stated acceptance gate is met. The ledger must link primary evidence (`evidence_url`), the review decision (`review_url`), and independent validation (`independent_review_url`).

The maintainer should document the exact scope of the accepted claim in the review issue before updating the JSON. Narrow results can be credited without declaring a broad question solved. Contributors may challenge a status with new evidence. Every ledger edit is visible in Git history.

The site progress percentage counts verified questions in this pilot list. It is not a metric of absolute distance to human superintelligence.

