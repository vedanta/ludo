# Ludo Game - Deployment Checklist

## Pre-Deployment Setup

### 🔧 Infrastructure Prerequisites
- [ ] AWS account with appropriate IAM permissions
- [ ] AWS CLI configured with credentials (`aws configure`)
- [ ] Terraform installed (v1.5+)
- [ ] Docker installed for local testing
- [ ] Domain name registered (optional but recommended)

### 🗄️ Backend Setup
- [ ] Create S3 bucket for Terraform state:
  ```bash
  aws s3 mb s3://ludo-terraform-state-$(date +%s)
  ```
- [ ] Create DynamoDB table for state locking:
  ```bash
  aws dynamodb create-table --table-name ludo-terraform-locks \
    --attribute-definitions AttributeName=LockID,AttributeType=S \
    --key-schema AttributeName=LockID,KeyType=HASH \
    --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5
  ```
- [ ] Update `infra/terraform/main.tf` with your S3 bucket name

### 🔐 GitHub Repository Setup
- [ ] Repository created and code pushed
- [ ] GitHub secrets configured:
  - [ ] `AWS_ACCESS_KEY_ID`
  - [ ] `AWS_SECRET_ACCESS_KEY`
  - [ ] `AWS_ACCOUNT_ID`
- [ ] GitHub environments configured:
  - [ ] `staging` (no restrictions)
  - [ ] `production` (require reviewer approval)

## Stage 1: Infrastructure Deployment

### 🏗️ Deploy Staging Infrastructure
- [ ] Navigate to terraform directory: `cd infra/terraform`
- [ ] Initialize Terraform: `terraform init`
- [ ] Review staging plan: `terraform plan -var-file=environments/staging.tfvars`
- [ ] Deploy staging: `terraform apply -var-file=environments/staging.tfvars`
- [ ] Verify infrastructure outputs:
  - [ ] VPC ID
  - [ ] ECS cluster ARN
  - [ ] ALB DNS name
  - [ ] ECR repository URL

### 🏭 Deploy Production Infrastructure
- [ ] Review production plan: `terraform plan -var-file=environments/production.tfvars`
- [ ] Deploy production: `terraform apply -var-file=environments/production.tfvars`
- [ ] Verify production outputs match expected values

## Stage 2: Application Deployment

### 🔨 Build and Push Images
- [ ] Ensure application builds successfully:
  ```bash
  cd src/frontend
  npm run build
  ```
- [ ] Docker image builds without errors:
  ```bash
  docker build -t ludo-frontend .
  ```
- [ ] Push initial image to ECR (or let CI/CD handle this)

### 🚀 Deploy to Staging
- [ ] Trigger staging deployment (automatic on main branch push)
- [ ] OR manually deploy: `./scripts/deploy.sh staging latest`
- [ ] Verify staging deployment:
  ```bash
  ./scripts/verify-deployment.sh staging
  ```
- [ ] Run staging smoke tests:
  ```bash
  ./scripts/smoke-test.sh staging
  ```

### ✅ Staging Verification
- [ ] Application loads at staging URL
- [ ] Health endpoint responds (`/health`)
- [ ] Game functionality works
- [ ] Performance is acceptable (< 3s load time)
- [ ] Security headers present
- [ ] SSL certificate valid

## Stage 3: Production Deployment

### 🔍 Pre-Production Checks
- [ ] All staging tests passing
- [ ] Security scan completed with no critical issues
- [ ] Performance benchmarks met
- [ ] Monitoring dashboards configured
- [ ] Runbooks and documentation updated

### 🎯 Production Release
- [ ] Create release tag: `git tag -a v1.0.0 -m "Release v1.0.0"`
- [ ] Push tag: `git push origin v1.0.0`
- [ ] Monitor GitHub Actions deployment
- [ ] OR manually deploy: `./scripts/deploy.sh production v1.0.0`

### 🏥 Production Health Checks
- [ ] Verify production deployment:
  ```bash
  ./scripts/verify-deployment.sh production
  ```
- [ ] Run production smoke tests:
  ```bash
  ./scripts/smoke-test.sh production
  ```
- [ ] Monitor CloudWatch dashboards for 30 minutes
- [ ] Check error rates and performance metrics
- [ ] Verify auto-scaling configuration

## Stage 4: DNS & Domain Setup (Optional)

### 🌐 Domain Configuration
- [ ] Update Route53 nameservers at domain registrar
- [ ] Verify DNS propagation: `dig ludo-game.com`
- [ ] Test custom domain access
- [ ] Configure CDN domain (cdn.ludo-game.com)
- [ ] Set up health checks and monitoring

## Stage 5: Monitoring & Alerting

### 📊 CloudWatch Setup
- [ ] Verify dashboards are populated with data:
  - [ ] ECS service metrics
  - [ ] ALB performance metrics
  - [ ] Application-specific metrics
- [ ] Test CloudWatch alarms:
  - [ ] High CPU utilization
  - [ ] High memory utilization
  - [ ] Application errors
  - [ ] Response time degradation

### 🔔 Alert Configuration (Optional)
- [ ] Configure SNS topics for critical alerts
- [ ] Set up Slack/email notifications
- [ ] Test alert delivery
- [ ] Document escalation procedures

## Stage 6: Security Hardening

### 🛡️ Security Verification
- [ ] WAF rules are active and logging
- [ ] Rate limiting is functional
- [ ] SSL/TLS configuration scored A+ (ssllabs.com)
- [ ] Security headers implemented
- [ ] No sensitive data in logs
- [ ] Access controls properly configured

### 🔐 Security Testing
- [ ] Run vulnerability scan on deployed application
- [ ] Verify HTTPS redirect works
- [ ] Test rate limiting behavior
- [ ] Verify WAF blocks malicious requests

## Stage 7: Performance & Load Testing

### ⚡ Performance Verification
- [ ] Page load time < 2 seconds
- [ ] Time to First Byte (TTFB) < 500ms
- [ ] Core Web Vitals all green
- [ ] CDN cache hit ratio > 80%

### 📈 Load Testing (Optional)
- [ ] Run load test simulating expected traffic
- [ ] Verify auto-scaling triggers work
- [ ] Monitor performance under load
- [ ] Document performance baselines

## Stage 8: Backup & Recovery

### 💾 Backup Verification
- [ ] ECR images properly tagged and retained
- [ ] CloudWatch logs retention configured
- [ ] Terraform state backup verified
- [ ] Documentation and runbooks current

### 🔄 Disaster Recovery Testing
- [ ] Test rollback procedure:
  ```bash
  ./scripts/rollback.sh production v1.0.0
  ```
- [ ] Verify rollback completes successfully
- [ ] Test infrastructure recreation from Terraform
- [ ] Document RTO/RPO expectations

## Post-Deployment

### 📋 Documentation Updates
- [ ] Update README with production URLs
- [ ] Document any environment-specific configurations
- [ ] Update monitoring and alerting documentation
- [ ] Share access credentials with team (via secure method)

### 🎯 Go-Live Activities
- [ ] Announce launch to stakeholders
- [ ] Enable real user monitoring
- [ ] Begin collecting user feedback
- [ ] Monitor business metrics

### 🔄 Ongoing Maintenance
- [ ] Schedule regular security updates
- [ ] Set up automated dependency updates
- [ ] Plan capacity monitoring and scaling
- [ ] Document incident response procedures

---

## Quick Command Reference

### Emergency Commands
```bash
# Check application status
./scripts/verify-deployment.sh production

# Emergency rollback
./scripts/rollback.sh production v1.0.0

# Scale up quickly
aws ecs update-service --cluster ludo-production-cluster \
  --service ludo-production-frontend --desired-count 10

# Check logs
aws logs tail /ecs/ludo-production-frontend --follow
```

### Health Check URLs
- **Staging**: https://staging.ludo-game.com/health
- **Production**: https://ludo-game.com/health

### Monitoring URLs
- **CloudWatch Dashboards**: [AWS Console](https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards:)
- **ECS Console**: [AWS Console](https://console.aws.amazon.com/ecs/home?region=us-east-1#/clusters)

---

**Deployment Status**: ⬜ Not Started | 🟡 In Progress | ✅ Complete | ❌ Failed

**Checklist Version**: 1.0.0
**Generated**: $(date)
**Next Review**: $(date -d '+1 month')