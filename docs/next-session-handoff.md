# Final release handoff

## Current state

The `v1.0.0` tag points to `adbd11f` on `release/1.0.0`. Tagged CI and the image build passed. The user loaded the 1.0.0 image on Archer, started both services and confirmed the dashboard and functional checks worked. See `reports/final_acceptance.md` for the scope of the evidence.

## Read first

1. `README.md`, `USER_GUIDE.md` and `RELEASE.md`
2. `docs/build-and-release.md`, `docs/demo-quickstart.md` and `docs/service-contract.md`
3. `docs/work-log.md`, `docs/project_history.md` and `docs/rag-theme-grounding-review.md`
4. `reports/final_acceptance.md`, `reports/course_delivery_checklist.md`, `reports/report_support.md` and `reports/demo_plan.md`

## Continue

Use the accepted 1.0.0 hosted demo for the presentation. See `docs/demo-quickstart.md` for setup and `reports/demo_plan.md` for the demonstration. The [successful build](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225665904) provides the temporary image artifact. The [tagged Project tests](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225666019) passed. Public-service readiness has not been established.

## Constraints and decisions

Never access the D: drive. Keep datasets, model weights, logs and local environment files out of Git. Inspect only small samples of large data files. Preserve the existing model representation module paths because saved models may reference them.

The dashboard and API share the prediction service. MARBERT supplies labels and percentages. Optional RAG themes use selected comments and remain experimental. The report and presentation belong to the user's colleagues. Record evidence and limitations in the work log.
