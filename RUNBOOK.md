# Lab 8 RUNBOOK: the shortest path to a real run

**About screenshots:** I can't give you fake ones, and you shouldn't submit any. They'd be fabricated evidence
for a graded assignment, and a mismatch in a Jenkins UI is easy for a TA to spot. What this folder does is make
the real run as cheap as possible: the code is tested, the Jenkins image has everything preinstalled, and the
quality-gate fail/pass is two scripts. Expect roughly 60-90 minutes, most of it waiting on downloads and
creating free accounts.

**What is verified:** the Flask app, tests (19 pass, 100% coverage), pylint (10/10), bandit (clean), and that the
demo module drops coverage to 62% (so the 80% gate fails). See `evidence/local-check-output.txt`.
**What is NOT verified:** the Docker/Jenkins/SonarQube setup. I had no Docker here, so it follows the lab's own
steps but has never been started. Section 7 lists the likeliest hiccups.

---

## 1. Pick where to run it

**A. GitHub Codespaces (recommended for you: uses none of your C drive).** Free tier covers this. You get a
Linux box with Docker, and port 8080 can be made public, which solves the GitHub webhook problem.

**B. Local Docker Desktop.** Needs about 4 GB free plus RAM for two containers. With a full C drive, first go to
Docker Desktop > Settings > Resources > Advanced > *Disk image location* and move it to another drive. You also
need a tunnel (`ngrok http 8080`) so GitHub can reach Jenkins, then set `JENKINS_PUBLIC_URL` to that URL.

## 2. Put the code on GitHub (5 min)

1. Create a **public** repo (public means Jenkins can clone it without credentials), e.g. `microblog-lab8`.
2. Unzip this folder, then in it:
   ```
   git init -b main
   git add .
   git commit -m "MAINT-1: initial microblog with Jenkins pipeline"
   git remote add origin https://github.com/<you>/microblog-lab8.git
   git push -u origin main
   ```
3. (Option A) On the repo page: Code > Codespaces > Create codespace on main. Use its terminal for everything below.

## 3. Start Jenkins + SonarQube (10-15 min, mostly the first build)

Codespaces:
```
export JENKINS_PUBLIC_URL="https://${CODESPACE_NAME}-8080.app.github.dev/"
docker compose up -d --build
```
Local: `docker compose up -d --build` (set `JENKINS_PUBLIC_URL` to your tunnel URL first if you have one).

- Jenkins: port 8080, login `admin` / `admin123`. No setup wizard, plugins already installed.
- SonarQube: port 9000, login `admin` / `admin`, it makes you set a new password. It takes 1-2 minutes to boot.
- Codespaces: open the **Ports** tab, right-click port 8080 > Port Visibility > **Public**.

## 4. Configure SonarQube (5 min)

1. Top-right avatar > My Account > Security > generate a token (type *User token*). Copy it.
2. Quality Gates > Create, name `Lab8 Gate`, add these conditions:
   - Coverage on **New Code** is less than **80**
   - Maintainability Rating on **New Code** is worse than **B**
   - Code Smells (overall) is greater than **100**

   Then "Set as default".
3. Administration > Configuration > Webhooks > Create: name `Jenkins`, URL `http://jenkins:8080/sonarqube-webhook/`.
   (Without this, `waitForQualityGate` hangs until it times out.)

## 5. Configure Jenkins (15 min)

1. Manage Jenkins > Credentials > System > Global > Add: **Secret text**, ID `sonar-token`, paste the token.
2. Manage Jenkins > System > **SonarQube servers** > Add: Name `MySonar`, URL `http://sonarqube:9000`,
   token = `sonar-token`. Tick "Environment variables".
3. **Slack** (free workspace, channel `#jenkins-notify`): in Slack add the *Jenkins CI* app to that channel and copy
   its token. In Jenkins add it as Secret text, then Manage Jenkins > System > Slack: workspace subdomain,
   that credential, default channel `#jenkins-notify`, click **Test Connection**.
4. **Jira** (free Jira Cloud site, project key `MAINT`, create two issues: `MAINT-1` and `MAINT-2`):
   create an API token at id.atlassian.com, add it in Jenkins as Username with password (your email + token),
   then Manage Jenkins > System > Jira > add the site URL and that credential.
   (Jira keys are sequential, so `MAINT-204` from the slide would need 204 issues. Using `MAINT-1`/`MAINT-2` is fine.)
5. New Item > name `microblog` > **Pipeline** > Definition: *Pipeline script from SCM* > Git >
   your repo URL > Branch `*/main` > Script Path `Jenkinsfile` > Save.
6. Click **Build Now** once. This also registers the webhook and nightly triggers from the Jenkinsfile.

## 6. GitHub webhook + the gate demo (15 min)

1. Repo > Settings > Webhooks > Add: Payload URL `<JENKINS_PUBLIC_URL>github-webhook/`, content type
   `application/json`, events: Push (and Pull requests). After saving, open it > Recent Deliveries: you want the green tick.
2. Make the gate **fail**: `./demo/fail_gate.sh` (needs bash: Codespaces or Git Bash). Commit msg is `MAINT-1: ...`.
3. Make the gate **pass**: `./demo/pass_gate.sh`. Commit msg is `MAINT-2: ...`.
4. Optional: run with different keys, e.g. `FAIL_ISSUE=MAINT-1 PASS_ISSUE=MAINT-2 ./demo/fail_gate.sh`.

## 7. Screenshot checklist

| Deliverable | Where to capture it |
|---|---|
| Webhook delivered | GitHub repo > Settings > Webhooks > Recent Deliveries (green tick, 200) |
| Pipeline success | Jenkins job page, Stage View all green, after `pass_gate.sh` |
| Failed quality gate | SonarQube project page showing **Failed** (coverage condition) + Jenkins Stage View red at Quality Gate |
| Passed quality gate | SonarQube project page showing **Passed** + Jenkins green |
| Slack notification | `#jenkins-notify` showing a FAILED then a SUCCESS message |
| Jira linked build | Jenkins build page > Changes (issue key is a link), or the Jira issue |
| Nightly build config | Job > Configure > Build Triggers: "Build periodically" with `H 2 * * *`. If the box isn't ticked, tick it and type that schedule yourself |
| Jenkinsfile + reflection | `Jenkinsfile` and `REFLECTION.md` (edit it first) |

Don't screenshot tokens or passwords.

## 8. If something breaks

- **Image build fails on the sonar-scanner download:** the version in `jenkins/Dockerfile` may have moved; change `SONAR_SCANNER_VERSION` to a current one from the SonarSource scanner download page.
- **SonarQube container exits:** give Docker at least 4 GB RAM (`docker compose logs sonarqube`).
- **Quality Gate stage hangs ~5 min then fails:** the SonarQube webhook (step 4.3) is missing or wrong.
- **`sonar-scanner: command not found`:** you're on the stock `jenkins/jenkins:lts` image; rebuild with `docker compose up -d --build`.
- **Gate doesn't fail after `fail_gate.sh`:** SonarQube project > Project Settings > New Code, set it to *Previous version*, then re-push.
- **Webhook shows a red cross:** the 8080 port isn't Public (Codespaces) or your tunnel URL changed; fix the URL and Redeliver.
- **Slack/Jira errors:** the Jenkinsfile won't fail the build over Slack. Check the credential and use "Test Connection".
- **Codespace sleeps:** do all screenshots in one sitting; `docker compose up -d` brings the stack back with its data.
