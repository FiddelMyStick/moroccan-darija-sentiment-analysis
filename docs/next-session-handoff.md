# Final release handoff

## Current state

The `v1.0.0` tag points to `adbd11f` on `release/1.0.0`. The validated VM deployment is 0.5.2. The 1.0.0 source reorganizes offline modules and updates package and image defaults. The tagged CI and image build passed. VM acceptance remains pending.

## Read first

1. `README.md`, `USER_GUIDE.md` and `RELEASE.md`
2. `docs/build-and-release.md`, `docs/demo-quickstart.md` and `docs/service-contract.md`
3. `docs/work-log.md`, `docs/project_history.md` and `docs/rag-theme-grounding-review.md`
4. `reports/final_acceptance.md`, `reports/course_delivery_checklist.md`, `reports/report_support.md` and `reports/demo_plan.md`

## Continue

Download `darija-sentiment-1.0.0-best` from the [successful build](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225665904). Follow `docs/demo-quickstart.md` and validate the artifact alongside the working 0.5.2 demo before choosing the final demonstration deployment. The [tagged Project tests](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225666019) passed.

## Constraints and decisions

Never access the D: drive. Keep datasets, model weights, logs and local environment files out of Git. Inspect only small samples of large data files. Preserve the existing model representation module paths because saved models may reference them.

The dashboard and API share the prediction service. MARBERT supplies labels and percentages. Optional RAG themes use selected comments and remain experimental. The report and presentation belong to the user's colleagues. Record evidence and limitations in the work log.
