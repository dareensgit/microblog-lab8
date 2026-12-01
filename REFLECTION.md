# Lab 8 Reflection (DRAFT - edit this so it matches what actually happened on your run)

**What the pipeline does.** Every push to GitHub triggers Jenkins through a webhook. Jenkins builds a clean
virtualenv, runs pylint and bandit, runs the unit tests with coverage, and sends the coverage report to
SonarQube. SonarQube applies the quality gate, and if the gate fails Jenkins stops before the package stage.
Slack gets a message either way, and commits that start with a Jira key (like MAINT-1) show up linked on the build.

**What the quality gate showed.** I pushed an untested module (`legacy_report.py`) and total coverage fell from
100% to 62%, below the 80% rule, so the gate failed and the pipeline stopped at the Quality Gate stage. After I
removed the module, coverage went back up, the gate passed and the package was built. [Replace/add: the exact numbers you saw in SonarQube.]

**Why this helps maintenance.** Problems are caught on the push that causes them, not weeks later. The gate
makes "keep coverage and code smells under control" an automatic rule instead of something people have to
remember. Linking builds to Jira issues makes it easy to see which change broke or fixed what.

**What was hard.** [Replace with your real experience: e.g. the webhook needing a public URL, SonarQube needing
the webhook back to Jenkins for waitForQualityGate, plugin/credential setup.]

**What I would improve.** Run bandit as a gate instead of only archiving the report, add a lint threshold, and
deploy the package automatically to a staging server instead of just archiving it.
