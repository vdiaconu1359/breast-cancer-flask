# ANA680 Breast Cancer Classifier

Valentin Diaconu | National University

This project deploys the best-performing classifier from the previous module as a Flask application. The form accepts nine integer cytology scores and displays the XGBoost class prediction.

## Dataset and model

The included `data/Breast_Cancer_Data.csv` is the same headerless original UCI file used in the previous module, copied without content changes. It contains 699 observations. The training code excludes the sample identifier and drops 16 incomplete rows. It maps class 2 to benign and class 4 to malignant.

XGBoost achieved **97.08% test accuracy** on the reproduced stratified 75/25 split using seed 42. The held-out test set contained 171 records, of which 166 were classified correctly. The confusion matrix below uses actual classes for rows and predicted classes for columns.

| Actual / predicted | Benign | Malignant |
|---|---:|---:|
| Benign | 106 | 5 |
| Malignant | 0 | 60 |

The deployment model was fitted separately on all 683 complete records and saved to `models/breast_cancer_model.pkl`. The 97.08% result describes the earlier holdout run. The model refitted on all records has no independent test score in this project. The training data, model settings and holdout metrics are available in the repository. Load the pickle only from this trusted project.

This is a coursework demonstration. Use hypothetical scores for demonstrations and testing.

## Run locally

Run these commands from the extracted `breast-cancer-flask` directory with Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python train_model.py
python -m unittest discover -s tests -v
python -m flask --app app run
```

Open <http://127.0.0.1:5000/> after Flask starts. The root route displays the form. Sending all nine scores as `1` produces **Benign**. Sending all nine as `10` produces **Malignant**. The server validates each score and returns HTTP 400 if a score is missing or invalid.

## Vercel deployment

The application was originally prepared for Heroku. Only deployment configuration changed for Vercel; `app.py`, `templates/index.html`, `static/style.css`, `schema.py`, `train_model.py`, `Procfile` and `requirements.txt` are unchanged.

- `app.py` defines the top-level Flask instance `app`, which Vercel's Flask preset detects as the entrypoint.
- `vercel.json` (written by `vercel link`) declares the Flask service on `app.py` and routes all traffic to it.
- `.vercelignore` keeps the local virtual environment, tests and caches out of CLI uploads.
- `Procfile` and `gunicorn` remain in place, so the same folder still runs on Heroku or any Procfile-based host.

Live application: <https://breast-cancer-flask-three.vercel.app>

## GitHub Actions CI/CD setup

Two workflows are stored in `.github/workflows/`:

- `ci-cd.yml` — the original assignment workflow (**Test Flask and deploy to Heroku**), restored unchanged. Its deploy job only runs when the repository variable `HEROKU_APP_NAME` and secret `HEROKU_API_KEY` are configured; otherwise it is skipped.
- `ci-cd-vercel.yml` — **Test Flask and deploy to Vercel**, the workflow that currently deploys the live Vercel application.

The Vercel workflow runs on pull requests, pushes to `main` and manual dispatch:

1. **test** installs the pinned dependencies with Python 3.12, runs `pip check`, runs the Flask unit tests, retrains the model in a temporary directory and compares `models/metrics.json`.
2. **deploy** (only on `main`, after `test` passes) authenticates the Vercel CLI with GitHub OIDC via `vercel/authenticate-cli-action` (no long-lived Vercel token is stored), installs the Vercel CLI, runs `vercel pull` and `vercel deploy --prod`, then checks `/health` and a sample `/predict` form submission on the live URL. Vercel's build infrastructure builds the Python service; `vercel build` is not run on the runner because the local prebuilt path enforces a smaller function size limit than the 500 MB Python limit used by the cloud build.

The deploy job uses GitHub OIDC federation instead of a stored secret. Vercel trusts GitHub Actions tokens from this repository through an OIDC policy (`github-actions-breast-cancer-flask`, created with `vercel oidc-policies create`), which allows the `deploy`, `build (production)` and `env pull (production)` commands on this project only.

Repository variables required by the deploy job (set under **Settings → Secrets and variables → Actions → Variables**):

| Variable | Value |
|---|---|
| `VERCEL_ORG_ID` | `team_X9e1wQsSmSOOcflVH8uW6Kqk` |
| `VERCEL_PROJECT_ID` | `prj_vZFNyAHM16pUxVaK58l2DCB4OqPC` |

To recreate the OIDC policy from a signed-in Vercel CLI:

```bash
vercel oidc-policies create --name github-actions-breast-cancer-flask \
  --issuer https://token.actions.githubusercontent.com \
  --claim aud=https://github.com/vdiaconu1359 \
  --claim repository=vdiaconu1359/breast-cancer-flask \
  --command deploy --command "build (production)" \
  --command "env pull (production)" --project breast-cancer-flask
```

To recreate the deployment from this folder:

```bash
npm install --global vercel@latest
vercel link --yes --scope valentin-diaconu --project breast-cancer-flask
vercel deploy --prod --yes
```

## Troubleshooting

See [deployment diagnostics](DEPLOYMENT_STATUS.md) for the verification log. If a Vercel deployment fails, inspect the build output in the GitHub Actions job or in the Vercel dashboard's deployment build logs, and use `vercel logs <deployment-url>` for runtime errors. Capture the relevant error and avoid including credentials or submitted form data in the logs.

## References

- Wolberg, W. (1990). *Breast Cancer Wisconsin (Original)* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5HP4Z. The dataset was obtained from Dr. William H. Wolberg at the University of Wisconsin Hospitals, Madison, and is shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- GitHub Docs. *Building and testing Python*. https://docs.github.com/en/actions/tutorials/build-and-test-code/python
- Vercel Docs. *Deploy a Flask App on Vercel*. https://vercel.com/docs/frameworks/backend/flask
- Vercel Docs. *Using the Python Runtime with Vercel Functions*. https://vercel.com/docs/functions/runtimes/python
- Vercel Docs. *Deploying with Vercel CLI*. https://vercel.com/docs/cli/deploy
- Heroku Dev Center. *The Procfile*. https://devcenter.heroku.com/articles/procfile
