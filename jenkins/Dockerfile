# Jenkins with everything the pipeline needs already installed:
# python3 + venv, sonar-scanner and the plugins from the lab.
FROM jenkins/jenkins:lts-jdk17

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip unzip curl \
 && rm -rf /var/lib/apt/lists/*

ARG SONAR_SCANNER_VERSION=6.2.1.4610
RUN curl -fsSL -o /tmp/scanner.zip \
      https://binaries.sonarsource.com/Distribution/sonar-scanner-cli/sonar-scanner-cli-${SONAR_SCANNER_VERSION}-linux-x64.zip \
 && unzip -q /tmp/scanner.zip -d /opt \
 && mv /opt/sonar-scanner-${SONAR_SCANNER_VERSION}-linux-x64 /opt/sonar-scanner \
 && ln -s /opt/sonar-scanner/bin/sonar-scanner /usr/local/bin/sonar-scanner \
 && rm /tmp/scanner.zip

USER jenkins
RUN jenkins-plugin-cli --plugins \
    workflow-aggregator git github python slack sonar jira \
    timestamper pipeline-stage-view credentials-binding

# Creates the admin user and sets the Jenkins URL on first start (no setup wizard)
COPY init.groovy /usr/share/jenkins/ref/init.groovy.d/01-setup.groovy
