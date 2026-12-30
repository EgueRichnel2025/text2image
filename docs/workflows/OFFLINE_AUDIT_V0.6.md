# Offline planner output recovery and audit — v0.6

This workflow inspects saved planner outputs without loading Qwen, the adapter,
CUDA, or a Kaggle GPU session.

## Audit the v0.5 Kaggle archive

```bash
PYTHONPATH=src python3 -m text2image.pipeline.offline_audit \
  /home/richnel/Recuperation/text2image-kaggle-v0_5-output/text2image_semantic_guardrails_v0_5_artifacts.zip \
  --output /home/richnel/Recuperation/text2image-kaggle-v0_5-output/offline_audit_v0_6.json
```

The audit evaluates the raw response and every saved repair response
independently. It can extract a contract-valid JSON object from Markdown or
trailing prose, and can assemble disjoint root fragments only when their
contents are unambiguous. Conflicting duplicate root sections are rejected.
It never combines fragments across separate model attempts and never invents
or rewrites factual content.

## Run the local checks

```bash
PYTHONPATH=src python3 -m pytest -q
python3 -m compileall -q src tests
git diff --check
```

A structurally valid plan can still fail semantic checks. A plan passing both
sets of deterministic checks is only eligible for human factual review; it is
not automatically approved for image generation.
