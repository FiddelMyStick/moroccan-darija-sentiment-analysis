# Final acceptance notes

## Validated baseline

The user reported the 0.5.2 image running on Ubuntu with API health showing models loaded. A prediction request returned 401 without a bearer token and 200 with one. The dashboard produced a live theme summary with cited comments.

Legion reached the API and dashboard on the VM's Tailscale address. The dashboard port on the VM's LAN address failed to connect. Older demos remained running on their original ports.

## 1.0.0 candidate

The source groups data tools, training and research modules into separate packages and sets the project and release defaults to 1.0.0. The API and saved model representation import paths remain unchanged.

The [1.0.0 image build](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225665904) and [tagged Project tests](https://github.com/FiddelMyStick/moroccan-darija-sentiment-analysis/actions/runs/53225666019) passed. VM acceptance remains pending. Check image health, prediction, video fetching, CSV export and optional theme output before marking that artifact accepted.

## Limitations

Video-group validation macro F1 was 0.7428 for fine-tuned MARBERT in one run. Live sentiment percentages are predictions for a sample of comments. They do not measure accuracy. Latin Darija, sarcasm and mixed sentiment remain difficult.

The optional LLM selects themes from retrieved examples. Citations can be valid while a theme is inaccurate or incomplete. The best-model image contains one classifier, so comparisons across all ten models require the full model setup.
