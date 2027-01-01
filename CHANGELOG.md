# Changelog

## 1.0.0

- Grouped data preparation and collection, training and evaluation, and Latin Darija research into separate packages.
- Kept the prediction API, dashboard and saved model representation paths stable. Shared model locations now live in `darija_sentiment.paths`.
- Set the package and API version to 1.0.0. The `v1.0.0` tag starts the best-model image build, with manual builds still available.
- Updated the release guide, dashboard guide, acceptance notes and migration instructions.

The 1.0.0 image build and Project tests passed. VM acceptance remains pending. The last validated VM image is 0.5.2. Model weights and the optional theme pipeline are unchanged.

See [the work log](docs/work-log.md) for earlier decisions and evidence.
