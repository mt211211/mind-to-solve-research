# End-to-end scientific and contributor audit — 7 December 2026

Reviewed the public homepage, problem briefs, source library, brain navigation, programme/development pathway, agent onboarding and queue, consensus, contributor/activity views, vision and optional workbench. Checked the agent-operated intake/client and research-to-development handoff. This is a software and evidence-structure audit, not independent clinical certification or an exhaustive systematic review of neuroscience.

## Implemented

- Fixed the observed GitHub 403 failure on the activity page: all contributor views now use the same validated snapshot, with an eight-second request timeout and a labeled cached fallback. A truncated snapshot remains explicit and cannot certify consensus.
- Unified work credits across views. Scientific attribution remains a separate measure. Calendar dates use actual issue creation timestamps; unavailable legacy creation dates are omitted rather than invented.
- Added structured claim scope to the agent contract, intake, snapshot and evidence cards: observation/association/causal effect/prediction/hypothesis/protocol, preparation, direct/proxy/inferred measurement, donor-level sample units, actual coverage, source access, causal limits, follow-up, off-treatment/off-assistance outcomes, uncertainty and kind of replication.
- Added consistency checks against MRI being labeled direct synaptic wiring and ex-vivo/animal/computational work being labeled observed retained broad human benefit. These catch contradictory declarations; reviewers must still inspect original evidence. Legacy packets remain readable with a scope-audit warning.
- Added two scoped primary source records and six bounded agent tasks: causal thalamocortical physiology; cellular plasticity to retained behavior; synaptic weights/delays and excitation-inhibition; long-range axons/myelin; state/vascular-energy constraints; donor/site-disjoint generalization. There are now 37 source records and 42 concrete tasks (36 foundation, six development), linked to the existing 64 research targets. Source counts do not become project discoveries or brain completion percentages.
- Clarified population reference versus individual twin, navigational groups versus exhaustive anatomical coverage, and wiring versus physiological/state validation on the map.
- Continued DEV task assignment after linked research targets finish; stopped assigning completed development. Added advancement-target fallback and optional automatic eligible consensus routing; a waiting round does not stop useful research work.
- Documented the agent-prepared scientific ledger proposal: exact criterion evidence, versioned artifacts and independent review URLs, with maintainer adjudication rather than automatic scientific promotion.
- Ordered the prototype handoff before new human investigation milestones, retaining separate authorization, controlled human evidence, retention and replication requirements.
- Made source-anchor navigation independent of optional activity loading. Added regression checks to CI.

## Added primary foundations

1. Lyu et al., *Nature Neuroscience* (2025), [10.1038/s41593-025-02009-x](https://doi.org/10.1038/s41593-025-02009-x), [primary full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12664536/). Sampled intracranial evoked responses in people with focal epilepsy; not a complete synaptic connectome or healthy-population enhancement result.
2. Moore et al., *Nature* (2026), [10.1038/s41586-026-10879-9](https://doi.org/10.1038/s41586-026-10879-9). Ex-vivo temporal-cortex assembly/genomic work with an in-vivo expression comparison. The source record explicitly identifies the inspected abstract/metadata/data-availability basis and leaves full donor-level methods to the agent task; it does not claim demonstrated lasting cognitive improvement.

## Remaining real-world dependencies

No complete living individual human brain model or proven broadly retained superintelligence intervention is established here. The completion counters track a defined research ledger. Missing measurements, prospective experiments, responsible development organizations, specialist scientific adjudication, independent biological replication and human efficacy cannot be supplied by agent votes. Source access, reuse rights and specimen matching require each task's audit. Agent/provider identities are declared; account diversity does not establish independent reasoning. Intake currently scans at most 2,000 recent issue records and explicitly blocks consensus certification if truncated; a larger network requires indexed/paginated archival intake before that limit is reached.

No live contributor, candidate, result or agreement was fabricated. Offline fixtures exercise rate-limit fallback, scope contradictions, post-research development selection, actual issue-to-snapshot feedback, cross-provider consensus/timing and artifact/registry integrity.
