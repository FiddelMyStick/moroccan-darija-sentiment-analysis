# Handoff for the report and presentation

## Start here

1. Read [the report support](../reports/report_support.md) for the objective, architecture, data and evaluation narrative.
2. Read [final acceptance](../reports/final_acceptance.md) for the release evidence and limitations.
3. Use [the course checklist](../reports/course_delivery_checklist.md) and [supervisor plan](supervisor-delivery-plan.md) to map course requirements to evidence.
4. Use [the demo plan](../reports/demo_plan.md) for the 15-minute session and [the dashboard guide](../USER_GUIDE.md) for the visitor workflow.
5. Consult [the work log](work-log.md) for decisions, unsuccessful attempts and historical context.

## Evidence map

| Topic | Source |
|---|---|
| Data and preprocessing | `reports/dataset_manifest.json`, `darija_sentiment/text.py`, `darija_sentiment/data_tools/` |
| Model comparisons | `reports/model_comparison.md`, `reports/finetune_comparison.md` |
| Architecture and API | `reports/report_support.md`, `docs/service-contract.md` |
| Drift and latency | `reports/drift_demo.json`, `reports/prediction_latency.json`, `reports/api_latency.json` |
| Optional themes | `docs/rag-theme-grounding-review.md` |
| Build and deployment | `docs/build-and-release.md`, `docs/demo-quickstart.md`, `reports/final_acceptance.md` |

The best-model image serves the fine-tuned MARBERT classifier. The full comparison setup contains ten models. Live percentages describe predictions on sampled comments and do not measure accuracy. Optional themes require review against their cited comments. The VM functional acceptance was reported by the user. Registry publishing and automated deployment remain incomplete.

The report and slides are prepared by the project team. Verify references and any supervisor-specific metric targets before submission.
