# ScientificSean exhaustive audit protocol

Scope confirmed 9 December 2026: every cited paper and every substantive claim in each of the 2,207 frozen inventory entries. The inventory is not an audited evidence base.

## Required record for each article

1. Inspect every accessible scientific section, expanded facts, tables, FAQ, history, evidence labels, cautions and commercial disclosures. Record inaccessible or account-only sections explicitly.
2. Enumerate atomic claims in original paraphrases. Include chemical identity, numerical affinity, kinetics, route, efficacy, mechanism, adverse effects, interactions, contraindications, regulatory status, persistence and absolutes such as “no toxicity”. Keep repeated occurrences and conflicting wording traceable to their locations.
3. Map each claim to its actual citation(s), or flag it uncited. Separate exact molecule, stereoisomer, formulation, ingredient, combination, analog and class background. Separate direct binding, downstream expression and hypotheses.
4. Resolve every cited paper to its primary publication; inspect full methods, results, tables, figures, supplements, limitations and disclosures. An abstract or search excerpt is not full verification. Record access failures and the portion actually examined.
5. Check corrections, retractions, expressions of concern and linked notices. Record where and when checked; never infer clean publication status from the absence of a badge.
6. Extract population/preparation, sample unit, allocation, controls, blinding, exclusions, endpoints, effect uncertainty, multiplicity, attrition, observation period, funding and laboratory independence. Do not mistake repeated studies from one laboratory for independent replication.
7. Classify claims as supported within a stated scope, partially supported, contradicted, not established by cited evidence, or unresolved. “Not established” does not mean disproven. Retain access and certainty separately from the verdict.
8. For clinical translation, distinguish deficit rescue, acute task performance, biomarkers and brain-network changes from retained broad cognitive capability after a documented washout. A crossover washout interval is not a demonstrated durability endpoint.
9. Date regulatory and registry searches, specifying jurisdiction, intervention synonyms and search limits. Negative searches are bounded observations, not universal absence claims.

## Completion gate

An article is complete only when its claim inventory and reference inventory are explicitly reconciled, every claim has an evidence-linked disposition, every cited paper has a documented full review including applicable supplements and publication-status checks, and the article has no unresolved access gaps. Account-only content has not been audited in this project. Public-only coverage must remain visible.

An audit conclusion may reject a claim; completeness does not require a positive result. An inaccessible paper can receive an access disposition but does not satisfy “verify every cited paper”.

## Agent contribution format

Submit original notes in `entries/<slug>.json`, with `claims[]` carrying stable IDs, article section, paraphrase, cited URLs, verdict, examined source locations and remaining limitations. Put reusable publication checks in `papers.json`. Do not submit pasted wiki narrative or downloaded paywalled content. Include `claim_inventory_complete`, `reference_inventory_complete`, `all_substantive_claims_dispositioned`, `all_papers_verified` and `access_gaps` explicitly.

Run `python tools/sean-audit-ledger.py` to regenerate the all-entry ledger and status report. That command only validates and summarizes records; it performs no research and earns no scientific progress. It cannot promote a partially checked article to complete.

No audit automatically unlocks a brain region, closes a research target, changes consensus eligibility or validates a supplement. An independently reviewed, primary-supported evidence packet must pass the project's existing scientific and clinical gates before integration. Commercial links, rankings, protocols and self-experiment instructions are not candidate evidence.
