# Verification and deployment diagnostics

## Local verification

| Check | Result |
|---|---|
| Python 3.12 virtual environment and pinned dependencies | Installed. `pip check` reported no broken requirements. |
| Source dataset | Byte-for-byte match with the CSV from the previous module. |
| Retraining | 97.08% on the reproduced holdout. The separate deployment pickle fit 683 complete observations. |
| Flask application tests | Four passed, covering form fields, health, both classes and invalid input. |
| Gunicorn HTTP checks | `GET /` 200, `GET /health` 200, valid `POST /predict` 200, invalid `POST /predict` 400. |
| Workflow preparation | YAML parsed, shell blocks passed `bash -n`, and the retraining metrics comparison passed locally. |

## Publishing status

- **GitHub repository URL:** Pending authenticated repository creation and push. The GitHub CLI returned the message below, and the repository creation page redirected to GitHub sign-in.
- **Heroku application URL:** Pending access to an authorized Heroku app and web dyno. Opening the Heroku dashboard redirected to the Heroku login page.

```text
You are not logged into any GitHub hosts. To log in, run: gh auth login
```

The publishing checks identified missing authenticated access. No remote build started, so GitHub Actions and Heroku runtime logs are unavailable. The local virtual environment, test and Gunicorn results establish that the model and application run in the workspace. A successful cloud release remains unverified.
