# Semantic review of Kaggle v0.5 outputs — v0.6.1

## What changed

The semantic validator now checks a curated set of country/demonym identities in
positive visual fields and detects generated logos even when the no-logo rule
is embedded in a longer rendering-policy sentence. Regional descriptions such
as "African" are not treated as a country identity. Country coverage is
explicit and finite; this lexical guard is not a universal nationality parser.

## Re-audit the archived model outputs

```bash
PYTHONPATH=src python3 -m text2image.pipeline.offline_audit \
  /home/richnel/Recuperation/text2image-kaggle-v0_5-output/text2image_semantic_guardrails_v0_5_artifacts.zip \
  --output /home/richnel/Recuperation/text2image-kaggle-v0_5-output/offline_audit_v0_6_1.json
```

The original model responses remain immutable. The audit now reports the
unsupported Australian identity, positive organizer logo, readable-text
instruction, lighting term in the palette, and unsupported factual claim.
These historical outputs are not silently rewritten or marked successful.

## Corrected candidates

`data/reviews/visual_plan_semantic_repairs_kaggle_v0.5_v0.6.1.json` contains
source-bound candidate plans for TI-OPP-001 and TI-OPP-009. Each candidate has
the SHA-256 of its normalized source record, a correction rationale, and the
status `candidate_for_human_factual_review`.

The candidate plans pass the current structural and deterministic semantic
gates. That result is not factual approval and does not authorize image
generation. A person must still verify every factual statement against the
original opportunity evidence and approve the plan explicitly.

## Validation

```bash
PYTHONPATH=src python3 -m pytest -q
python3 -m compileall -q src tests
git diff --check
python3 scripts/validate_project.py
```

No model inference, CUDA, training, or Kaggle session is required for this
workflow.
