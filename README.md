# Lab 8: CI/CD with Jenkins (Flask microblog)

- `app/`, `tests/`, `run.py`: small Flask API and its unit tests
- `Jenkinsfile`: checkout > install > pylint/bandit > pytest+coverage > SonarQube > quality gate > package, plus Slack notification and nightly trigger
- `sonar-project.properties`: SonarQube config
- `jenkins/`, `docker-compose.yml`: Jenkins (python, sonar-scanner, plugins preinstalled) + SonarQube
- `demo/`: scripts that push an untested module (gate fails) and remove it again (gate passes)
- `evidence/local-check-output.txt`: real local test/lint output (not Jenkins evidence)
- `RUNBOOK.md`: start here
- `REFLECTION.md`: draft, edit it before submitting

Quick local check without Docker: `python -m venv venv && venv/bin/pip install -r requirements.txt -r requirements-dev.txt && venv/bin/pytest --cov=app`
