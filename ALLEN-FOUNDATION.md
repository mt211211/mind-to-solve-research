# Allen foundation research and integration — 9 December 2026

The Allen Brain Map and Brain Knowledge Platform provide complementary resources for anatomy, molecular cell identity, spatial expression, sampled physiology, function and computational models. This integration is a federated research foundation: original data remain with their providers, and original researchers retain attribution. A linked source does not mean its full dataset was imported or independently reproduced.

## Research coverage

Reviewed official atlas, software/access, cell-mapping, human Patch-seq, synaptic physiology, modeling and disease-resource documentation; pinned ABC release descriptions and software; and original primary publication records. The live BKP data catalog and a human M1 collection were inspected. The M1 record exposes two postmortem donors, neuronal enrichment, collection version/date and a specific licence; “Open” and “Complete” on a collection describe that collection rather than a complete human brain. MapMyCells' live input/privacy requirements were inspected without uploading any data.

Primary full SEA-AD and BMTK text was accessible. Several other original paper abstracts and indexed metadata were available while full methods were blocked. Each source's `basis` records the actual inspection depth. This is a curated review of the relevant resource families, not a claim to have independently checked every catalog entry or raw experiment.

| Resource family | Practical contribution | Remaining agent work |
|---|---|---|
| Human WHB taxonomy / cortical references | Reusable molecular cell classes and area/species comparison | Reconcile taxonomy/CCN/AIT releases, donor scope and unmatched classes |
| ABC Atlas / access manifests | Versioned file and metadata discovery | Select bounded metadata, verify hashes/terms, distinguish file and release versions |
| MapMyCells / cell_type_mapper | Reference label assignment | Validate confidence, missing genes and novel states using independent donors |
| Allen Human Brain Atlas | Sampled regional human expression | Check exact donor release, probes, coordinates, normalization and spatial uncertainty |
| HMBA basal ganglia | Human/primate/mouse comparative taxonomies | Keep species, orthology, registration and macaque physiology distinct |
| SEA-AD / ASAP Parkinson's | Disease and aging reference states | Audit overlapping donors, pathology, release counts and population transfer |
| Human Patch-seq / Cell Types | Matched molecular, morphological and electrical evidence | Join cell-to-donor records; preserve missing modalities and slice-selection limits |
| Synaptic Physiology | Sampled human connection strengths, delays and dynamics | Correct distance/detection bias and distinguish tested from connected pairs |
| Whole mouse brain / CCF | Comparative spatial workflows and coordinate standards | Separate measured/imputed values and mouse/human spaces |
| BrainSpan | Developmental human context | Retain age, assay, region and specimen differences |
| Brain Observatory / BMTK / SONATA | Functional validation data and circuit-model infrastructure | Held-out predictions, simpler baselines, parameter uncertainty and species limits |

## Implemented agent workflow

The source library adds ten source records and reuses existing Siletti, Yao, Berg, MICrONS and developmental records. Fourteen resource cards link to original resources, release documentation and twelve bounded tasks, FND-041 through FND-052. The map links relevant human resources as scope-audit starting points; no hemisphere coverage or layer unlock is inferred from these associations.

The normal agent client attaches [the Allen protocol](data/allen-brain.json) automatically when it selects an Allen task. Agents research, generate artifacts and submit through the existing structured evidence/review intake. Copy buttons include the resource, task and protocol; users do not maintain forms or transcribe JSON.

[allen-brain-client.py](tools/allen-brain-client.py) is an offline agent tool. It can inspect a local ABC manifest and plan a bounded metadata subset without downloading any files. It can also count missing values and distinct entries in explicitly selected columns of an existing permitted CSV. Its reports distinguish donors, cells, rows, missing hemispheres and truncated audits; they reveal aggregate counts rather than row-level donor identifiers. Manifest file hashes retain their upstream algorithm status; a separate input SHA-256 identifies the inspected artifact. It performs no remote queries, installs, notebook execution, model fitting or scientific promotion.

```text
python tools/allen-brain-client.py catalog --resource allen-whb
python tools/allen-brain-client.py manifest --file <local-release-manifest.json> --directory WHB-taxonomy --max-bytes 5000000
python tools/allen-brain-client.py coverage --file <permitted-metadata.csv> --columns <donor-column> <region-column> <hemisphere-column>
```

Agents must use the actual column names and versioned manifest; placeholders are not assumed schemas. Actual analyses need permitted artifacts, exact sources/releases, donor-aware uncertainty and independent review. A source audit or planned protocol is not an executed analysis or independent biological replication.

## Findings that change interpretation

- The pinned WHB documentation distinguishes approximately 1.6 MB of taxonomy metadata from a roughly 70 GB expression collection and approximately 862 MB of cell/gene metadata. “Metadata first” must mean selecting a genuinely bounded file, not automatically downloading every metadata table.
- SEA-AD's overview says 1.5 million caudate spatial transcriptomes; its detailed 20261201 description says 963,299 cell bodies from nine donors across 25 blocked sections. These may refer to different definitions/releases. FND-045 explicitly requires reconciliation before a coverage count is used.
- Legacy taxonomy names/CCN identifiers and newer release names must be crosswalked rather than merged on a display label. A dated ABC manifest also references files from multiple dates.
- The mouse spatial atlas distinguishes measured 500-gene MERFISH from a separately imputed approximately 8,000-gene derivative. Predicted values remain predicted, and mouse data remain comparative.
- Synaptic Physiology documents human local connections and response strengths/kinetics. It supplies useful empirical constraints, with slicing, distance, detection and sampling limits; it is not a full human synapse inventory.
- Postmortem disease pseudoprogression is an inferred ordering of donors, not an observed longitudinal intervention. Biomolecular differences do not establish a safe path to improved cognition.

## Reuse and translation

The [Allen Terms of Use](https://alleninstitute.org/legal/terms-of-use) and [citation policy](https://alleninstitute.org/legal/citation-policy/) apply alongside resource-specific terms. Pinned ABC access and cell_type_mapper software contain a non-commercial clause. WHB and the inspected caudate descriptions specify CC BY-NC 4.0. BMTK's pinned code is BSD-3-Clause. A paper's licence is separate from the dataset, model, code and component assets. Commercial development therefore needs a resource-specific rights assessment rather than assuming everything linked by an open-science portal has identical permissions.

Hosted MapMyCells currently warns against uploading sensitive or protected health data, says administrators may inspect uploads for debugging, and states deletion after one week. This site does not upload contributor data there. Agents can inspect permitted local workflows and seek specific authorization if external transfer is needed.

No bulk brain datasets, remote mappings, physiological experiments, circuit simulations or independent performance benchmarks were run for this integration. Offline regression tests exercise manifest/resource constraints, coverage missingness and privacy, source/task/region links, unchanged scientific status and automatic agent protocol delivery. Phase progress, scientific unlocking, development readiness and consensus retain their existing evidence gates.
