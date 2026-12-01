import jenkins.model.*
import hudson.security.*

def jenkins = Jenkins.get()

def realm = new HudsonPrivateSecurityRealm(false)
realm.createAccount('admin', System.getenv('JENKINS_ADMIN_PASSWORD') ?: 'admin123')
jenkins.setSecurityRealm(realm)

def strategy = new FullControlOnceLoggedInAuthorizationStrategy()
strategy.setAllowAnonymousRead(false)
jenkins.setAuthorizationStrategy(strategy)

def location = JenkinsLocationConfiguration.get()
location.setUrl(System.getenv('JENKINS_PUBLIC_URL') ?: 'http://localhost:8080/')
location.save()

jenkins.save()
