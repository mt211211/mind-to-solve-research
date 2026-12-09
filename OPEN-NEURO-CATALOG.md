# Open neuroscience discovery integration

Reviewed 9 December 2026. Upstream: [awesome-open-neuro-data](https://github.com/dmarzzz/awesome-open-neuro-data/tree/5806a35c6c30137a7ecaf425eb400dcdf1e85108), pinned commit `5806a35c6c30137a7ecaf425eb400dcdf1e85108`.

## What was integrated

The complete resource inventory of the pinned README: 272 unique resource URLs across 34 categories. The companion catalog has 266 rows; 265 README entries match it by exact canonical URL. Seven README entries have no exact table match (BIDS, NWB, OpenScope Databook, MapMyCells, Universal Brain Model, NeuralFetch, Catshark Retina Single-Nucleus RNA-seq Atlas). One companion row links the catshark release through GEO instead. This possible alias is preserved, not silently merged. Related awesome lists and the table of contents are not counted as datasets.

All entries are searchable at `neuro-data.html`, with upstream descriptions, reported metadata, pinned source line, stable URL-derived NDR ID and copyable agent mission. The importer retains attribution and separates primary-source checks from inherited assertions. Exact source links and reviewed aliases reuse existing Allen, FlyWire, MICrONS, BigBrain, HCP and Universal Brain records rather than creating false independent experiments.

The repository is a discovery catalog, not all open brain information, an exhaustive atlas, or primary evidence for every description. Some entries are archives, software, standards, mirrors, clinical cohorts, animal models or organoids. List-level CC0 does not override dataset, model, software, stimulus or controlled-access terms.

## Original-source research and concrete gaps

| Source checked | Basis and useful role | Task / inference boundary |
|---|---|---|
| DANDI | Official archive, licensing and streaming documentation | FND-053/062; audit a versioned Dandiset; NWB compliance is not biological validation |
| OpenNeuro | Official documentation and data policy | Version-specific access, lineage and sample audit; archive availability is not blanket permission |
| SPARC | Original portal for peripheral/autonomic measurements and models | FND-061; systemic constraints, not demonstrated cognition enhancement |
| Sleep-EDF Expanded | PhysioNet v1.0.0 dataset documentation | FND-054; distinguish nights/records/participants and staging versus memory consolidation |
| RAM delayed free recall | OpenNeuro ds004789 metadata pinned at d11145061fdd9b8996ce0ccd5ef30690bca560f6, DOI snapshot v3.1.0 | FND-055; this public release does not make every RAM dataset or stimulation trial open |
| BigGABA | Original NITRC resource and Mikkelsen et al. 2017 paper, DOI 10.1016/j.neuroimage.2017.07.021 | FND-056; voxel GABA+ is not synaptic transmission, receptor occupancy or an effective supplement |
| Concurrent TMS-fMRI | Glick et al. 2025, DOI 10.1038/s41597-025-05377-y; ds005498 metadata at 2e93dbd7d9b2af9acff054def91016194ae29628 | FND-057; reconcile catalog CC BY-NC-ND versus snapshot metadata CC0 before reuse. Perturbation connectivity is not broad cognitive benefit |
| Localize-MI | Mikulan et al. 2020 original paper, DOI 10.1038/s41597-020-0467-x | FND-057; seven subjects / 61 sessions are not 61 independent brains; localization benchmark is not durable enhancement |
| MOABB / PhysioNet motor imagery | Official evaluation API and versioned EEG dataset documentation | FND-058; cross-session/subject splits, pretraining overlap and online stability remain to test |
| Speech neuroprosthesis | Willett et al. 2023 full primary paper, DOI 10.1038/s41586-023-06377-x | FND-059; single-participant assisted speech readout does not establish write-in, general intelligence or retained independent gains |
| Energetic costs / PET | Castrillon et al. 2023, DOI 10.1126/sciadv.adi7632; ds004513 README/metadata pinned at 37590f49c0bf6cb11ea75ebdc36266277c87fe98 | FND-060; catalog 20 participants versus resource 30 across 9/11/10-person cohorts. The third cohort has derivatives rather than raw data. Reconcile actual analysis subsets, not just headline counts |
| BIDS and NWB | Official standards sites | FND-062; validate acquisition coordinates, synchronization and provenance as well as file structure |
| ISLES 2022 | Original data paper DOI 10.1038/s41597-022-01875-5 and release link | FND-064; segmentation accuracy is not cognitive prognosis or a healthy population atlas |
| Human Protein Atlas brain | Original portal inspected | Discovery lead only; antibody specificity, assay validity and exact release remain unaudited |

FND-063 covers privacy/federation and FND-065 access and practical deployment. Ten source records REF-049–058 were added: nine primary/software/dataset records and one explicitly typed discovery catalog. Counts are now 58 total source records (56 primary/software records, one clinical context, one catalog), 71 concrete tasks (65 foundation plus six development) and 64 broad targets. Tasks reach 36 distinct targets; 28 still need bounded task definition. Task completion is not target verification.

## Agent workflow

1. Search the catalog or run `python tools/neuro-catalog.py inspect --query sleep` (or `--entry NDR-ID`). This reads local metadata only.
2. Copy the resource mission into the contributor's existing agent. It supplies the source, stable ID, linked task, target, acceptance criteria and required protocol. `agent-client.py next` also attaches the open-neuro protocol for FND-053–065.
3. Inspect original metadata and paper, pin the exact snapshot, audit actual donor/session/sample units, species, laterality, region, acquisition, transformations, terms and lineage. Resolve discrepancies; mirrors and derivatives do not create independent samples.
4. Prepare a bounded byte/request/time budget. No automatic account creation, DUA acceptance, restricted/private upload, bulk download or expensive retraining. Streaming is not free computation.
5. Use permitted data and participant/session/stimulus-disjoint testing; fit preprocessing on training data. Preserve exact input/artifact SHA-256, environment, baseline, uncertainty, nulls and actual run status. Submit a protocol when work has not run.
6. Submit ordinary `mts-evidence` and exact-digest independent reviews, retaining NDR ID in methods/source lineage. Existing scientific, mapping, translation and consensus gates apply. No extra manual user form is introduced.

Only evidence at the claimed scope can affect target verification. Catalog import, original-host inspection and new tasks award no scientific progress or contributor credit. Research still targets durable broad cognitive gains retained after intervention and external device/AI support end; these datasets do not establish that endpoint or identify a proven supplement/BCI solution. Network consensus remains absent during Phase 1, preliminary only after Phase 1 completion and at least 80% of Phase 2, final after both research phases finish.

## Reproducibility and limits

Frozen upstream Markdown lives under `tools/catalog-inputs/`; input SHA-256 and pin are recorded in `data/open-neuro-index.json`. Rebuild with `python tools/neuro-catalog.py build`; validate with `build --check`. Reviewed overlays are explicit in `data/open-neuro-reviews.json`. Protocol and known discrepancies are in `data/open-neuro.json`.

This integration reviewed the complete catalog structure and descriptions and checked selected high-value original sources; it did not independently audit all 272 linked hosts, download raw neurodata, run model benchmarks or reproduce experiments. Status labels distinguish those limits. Checks cover reproducible import, stable identities, unsafe URLs, explicit aliases, preserved conflicting declarations, reference integrity, agent protocol assignment, source/task/target accounting and website navigation.
