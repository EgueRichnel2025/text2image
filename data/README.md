# Data inventory

## Canonical sources
benchmark/opportunities_pilot_v0.1.json contains the source opportunity records used by the pilot. The Markdown rendering and opportunity template sit alongside it.

## Training data
training/ contains the original v0.1 and v0.2 archives, the v0.2.1 candidate archive and its expanded JSON pair file. Do not overwrite historical versions.

## Benchmark data
benchmark/ contains earlier visual briefs and prompt revisions, controlled visual test cases and the independent holdout. The holdout input and reviewer reference are deliberately stored in separate subdirectories.

## Holdout leakage rule
Only files under benchmark/holdout/v0.1/inputs/ may be supplied to the model. Files under reviewer_reference/ are evaluator-only and must remain inaccessible to training/inference notebooks until raw predictions have been saved.
