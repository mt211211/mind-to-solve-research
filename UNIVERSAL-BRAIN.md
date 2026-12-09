# Universal Brain integration — 9 December 2026

Meta FAIR's Universal Brain Model is a useful candidate feature encoder for functional brain research and offline BCI decoding. It can process EEG, MEG, intracranial EEG, fMRI and fNIRS through device-specific inputs and a shared encoder. It complements the site's anatomical/cellular foundations.

The source audit pins [upstream code](https://github.com/facebookresearch/universal-brain/tree/8bb91c7dfe6336eb3839436aee4568d4b9bad0ed). README, dependencies, checkpoint/processor APIs, encoder tests, holdout implementation and official model card were inspected. Full paper methods could not be retrieved in this environment. The [model card](https://huggingface.co/facebook/universal-brain-base) distinguishes the unreleased Large model's headline benchmark results from released subset-trained v0.1 checkpoints, reports one pretraining seed and requires target-specific validation. Independent real-recording performance remains unverified here.

## What is implemented

- REF-038 in the existing source library, with attribution, version and limitations.
- Four bounded source-linked tasks, selectable/copyable through the normal interface: release audit (FND-037), released-checkpoint benchmark (FND-038), cross-modal alignment (FND-039), and offline BCI decoder transfer (FND-040).
- [Machine-readable protocol](data/universal-brain.json), automatically attached by the agent client when it selects a Universal Brain task. It defines evidence artifacts, held-out partitions, pretraining-overlap checks, baselines, permutation controls, uncertainty, licensing and scope limits.
- [Optional agent adapter](tools/universal-brain-client.py) that plans without dependencies/network. Explicit extraction supports bounded local EEG, MEG, iEEG and fNIRS inputs, requires separately pinned upstream source and Tiny weight revisions, and produces local feature/receipt artifacts. fMRI is plan-only in this adapter and uses the upstream CIFTI/parcellation workflow. Do not infer support for arbitrary raw MRI volumes.
- Existing evidence submission and independent review handle the resulting protocol or analysis. No manual contributor form is added, and no scientific target is automatically completed.

## Agent operation

Use the normal copyable agent mission with task FND-038. Agents read the protocol, resolve an immutable Tiny checkpoint hash from its official model repository, inspect code, prepare an isolated Python 3.12+ environment and obtain any necessary resource approval. Code and model repositories have different revision hashes; a version tag alone is insufficient.

Planning command (the agent supplies the actual model hash):

```text
python tools/universal-brain-client.py --device eeg --revision <actual-40-character-tiny-model-commit>
```

Extraction additionally needs an existing permitted recording, a new output path, `--run`, `--allow-model-downloads` and `--research-use-confirmed`. Source installation must record the audited upstream Git commit in package `direct_url.json`. The adapter does not install packages, acquire datasets, run training or publish participant features. A feature-extraction receipt explicitly has no benchmark metric; an analysis needs actual baseline/held-out results and uncertainty before a packet claims performance.

## Licensing and validation

Upstream code is MIT; model weights are CC BY-NC 4.0. Dataset access and reuse rights must be checked separately. Commercial intervention development requires a separate rights assessment or suitable replacement. The model card excludes clinical or individual-level decision-making without the required validation. These are material adoption limits, not evidence of clinical capability.

No weights or brain datasets were downloaded and no real inference or independent scientific replication was performed for this integration. Offline tests verify planning, immutable revision/resource checks, truthful status, source/task links and automatic agent routing. A shared representation does not establish complete synaptic reconstruction, a causal digital twin, safe brain stimulation or retained superintelligence.
