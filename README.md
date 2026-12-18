# New Car

[Browse the rankings](https://hollanbm.github.io/new-car/) · [Investigations](https://hollanbm.github.io/new-car/investigations/) · [Scoring and costs](docs/methodology.md)

Compare active listings by score, asking price and estimated payment. Select a vehicle’s findings to see the VIN report, evidence, negotiation targets and outstanding checks. Model pages also retain archived listings.

## Update the inventory

- Edit [model tables](docs/models/) and [VIN reports](docs/investigations/) together. Follow the table format and research requirements in [AGENTS.md](AGENTS.md).
- Keep one report per uppercase VIN. Link each description to its report and each report back to its model.
- The build regenerates the home page and investigation directory. Edit the underlying records to update those pages.

## Local development

Install [Mise](https://mise.jdx.dev/) and run `mise install` from this repository. The project uses uv and the committed lockfile.

Run `pre-commit install` once per clone to enable the Git hook. Use `pre-commit run --all-files` to check the whole repository. The hook runs inventory tests on every commit, including deletions. The full site build and browser tests run separately.

| Command | Result |
|---|---|
| `mise run docs` | Preview at <http://localhost:8000> with live reload |
| `mise run docs-build` | Build the static site in `site/` |
| `mise run docs-test` | Rebuild, check inventory and links, and test navigation in headless Chromium |

The [documentation workflow](https://github.com/hollanbm/new-car/actions/workflows/docs.yaml) runs automatically only when files under `docs/` change. Pull requests build and test the site. Pushes to `main` also publish to GitHub Pages after checks pass. For changes to the generator or Zensical configuration alone, run the workflow manually on `main` to publish. The repository and site are public.
