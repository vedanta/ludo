# Ludo Game - Infrastructure & Deployment Guide

## Overview

This document provides comprehensive guidance for deploying the Ludo game infrastructure using AWS services with Terraform and GitHub Actions CI/CD.

## Architecture

### High-Level Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Route53   │────│   CloudFront │────│     ALB     │
│    (DNS)    │    │    (CDN)     │    │(Load Balancer)│
└─────────────┘    └──────────────┘    └─────────────┘
                                              │
                         ┌────────────────────┼────────────────────┐
                         │                    │                    │
                    ┌─────────┐          ┌─────────┐          ┌─────────┐
                    │   ECS   │          │   ECS   │          │   ECS   │
                    │ Task 1  │          │ Task 2  │          │ Task 3  │
                    └─────────┘          └─────────┘          └─────────┘
                         │                    │                    │
                         └────────────────────┼────────────────────┘
                                              │
                    ┌─────────────────────────────────────────────────────┐
                    │                VPC Network                          │
                    │  ┌─────────────┐                ┌─────────────┐    │
                    │  │   Public    │                │   Private   │    │
                    │  │   Subnet    │                │   Subnet    │    │
                    │  └─────────────┘                └─────────────┘    │
                    └─────────────────────────────────────────────────────┘
```

### Components

- **Frontend**: React/TypeScript application served via ECS Fargate
- **Load Balancer**: Application Load Balancer with SSL termination
- **CDN**: CloudFront for static asset delivery
- **Container Registry**: ECR for Docker image storage
- **Monitoring**: CloudWatch with custom dashboards and alarms
- **Security**: WAF with rate limiting and security rules

## Prerequisites

### Required Tools

```bash
# Install required tools
brew install terraform  # or download from terraform.io
brew install aws-cli     # or download from aws.amazon.com
brew install jq          # JSON processor
```

### AWS Setup

1. **AWS Account**: Ensure you have an AWS account with appropriate permissions
2. **AWS Credentials**: Configure AWS CLI with your credentials
3. **S3 Backend**: Create S3 bucket for Terraform state (see setup below)

### Initial Setup

```bash
# Configure AWS CLI
aws configure

# Verify access
aws sts get-caller-identity

# Create Terraform state bucket (replace with unique name)
aws s3 mb s3://ludo-terraform-state-$(date +%s)
aws s3api put-bucket-versioning \
  --bucket ludo-terraform-state-$(date +%s) \
  --versioning-configuration Status=Enabled

# Create DynamoDB table for state locking
aws dynamodb create-table \
  --table-name ludo-terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5
```

## Infrastructure Deployment

### 1. Environment Configuration

Update the Terraform backend configuration in `infra/terraform/main.tf`:

```hcl
terraform {
  backend "s3" {
    bucket         = "your-terraform-state-bucket"
    key            = "state/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "ludo-terraform-locks"
  }
}
```

### 2. Deploy Staging Environment

```bash
cd infra/terraform

# Initialize Terraform
terraform init

# Plan staging deployment
terraform plan -var-file=environments/staging.tfvars

# Apply staging infrastructure
terraform apply -var-file=environments/staging.tfvars
```

### 3. Deploy Production Environment

```bash
# Plan production deployment
terraform plan -var-file=environments/production.tfvars

# Apply production infrastructure (requires confirmation)
terraform apply -var-file=environments/production.tfvars
```

## CI/CD Setup

### GitHub Secrets

Configure the following secrets in your GitHub repository:

```
AWS_ACCESS_KEY_ID         # AWS access key
AWS_SECRET_ACCESS_KEY     # AWS secret key
AWS_ACCOUNT_ID           # Your AWS account ID (for ECR)
```

### Workflows

The CI/CD pipeline includes:

1. **CI (`ci.yml`)**: Automated testing, security scanning, and image building
2. **Staging Deploy (`deploy-staging.yml`)**: Automatic deployment on main branch
3. **Production Deploy (`deploy-production.yml`)**: Manual deployment with approval
4. **Rollback (`rollback.yml`)**: Manual rollback capability

### Environment Configuration

GitHub environments should be configured with protection rules:

- **staging**: No special protections (auto-deploy)
- **production**: Require reviewer approval, restrict to main branch

## Manual Deployment

### Using Scripts

```bash
# Deploy to staging
./scripts/deploy.sh staging latest

# Deploy to production
./scripts/deploy.sh production v1.0.0

# Verify deployment
./scripts/verify-deployment.sh production

# Run smoke tests
./scripts/smoke-test.sh production
```

### Using Docker Compose (Local Testing)

```bash
# Set environment variables
export ECR_REGISTRY=your-account.dkr.ecr.us-east-1.amazonaws.com
export IMAGE_TAG=v1.0.0

# Start production stack locally
docker-compose -f docker-compose.prod.yml up -d

# Check status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

## Monitoring & Observability

### CloudWatch Dashboards

Access your monitoring dashboards at:
- **Staging**: [CloudWatch Console](https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards:name=ludo-staging)
- **Production**: [CloudWatch Console](https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards:name=ludo-production)

### Key Metrics

- **Response Time**: Target < 100ms (p50), < 500ms (p95)
- **Error Rate**: Target < 1%
- **Availability**: Target > 99.9%
- **CPU Utilization**: Auto-scaling triggers at 70%
- **Memory Utilization**: Auto-scaling triggers at 80%

### Alarms

Critical alarms are configured for:
- High CPU/Memory utilization
- High response times
- 5xx error rates
- Unhealthy target count
- Application errors

## Security

### WAF Configuration

AWS WAF protects against:
- Rate limiting (2000 requests per 5 minutes per IP)
- Common web exploits
- Known bad inputs
- Bot traffic (production only)

### SSL/TLS

- **Certificates**: Managed by AWS Certificate Manager
- **Protocols**: TLS 1.2+ only
- **Cipher Suites**: Strong ciphers only

### Security Headers

Configure these headers in your application:
- `Strict-Transport-Security`
- `X-Content-Type-Options`
- `X-Frame-Options`
- `Content-Security-Policy`

## Scaling

### Auto Scaling Configuration

| Environment | Min | Max | CPU Target | Memory Target |
|-------------|-----|-----|------------|---------------|
| Staging     | 1   | 3   | 80%        | 85%           |
| Production  | 3   | 15  | 70%        | 80%           |

### Manual Scaling

```bash
# Scale ECS service
aws ecs update-service \
  --cluster ludo-production-cluster \
  --service ludo-production-frontend \
  --desired-count 5
```

## Backup & Disaster Recovery

### Infrastructure as Code

- All infrastructure is defined in Terraform
- State is backed up to S3 with versioning
- Complete environment can be recreated from code

### Application Data

- Container images are stored in ECR with lifecycle policies
- Application logs are retained for 30 days (production)
- CloudWatch metrics are retained according to AWS defaults

### Rollback Procedures

```bash
# Automated rollback via GitHub Actions
# (Use the rollback workflow in GitHub Actions UI)

# Manual rollback
./scripts/rollback.sh production v1.0.0

# Emergency rollback (direct ECS)
aws ecs update-service \
  --cluster ludo-production-cluster \
  --service ludo-production-frontend \
  --task-definition ludo-production-frontend:123
```

## Cost Optimization

### Resource Sizing

Current costs (estimated monthly):

| Environment | ECS | ALB | S3/CloudFront | CloudWatch | Total |
|-------------|-----|-----|---------------|------------|-------|
| Staging     | $25 | $16 | $5            | $10        | $56   |
| Production  | $50 | $16 | $15           | $25        | $106  |

### Cost Reduction Strategies

1. **Use Spot Instances**: For non-critical workloads
2. **Right-size Resources**: Monitor and adjust CPU/memory
3. **Clean Up**: Remove unused resources and old images
4. **Reserved Instances**: For predictable production workloads

## Troubleshooting

### Common Issues

#### Deployment Failures

```bash
# Check ECS service events
aws ecs describe-services \
  --cluster ludo-production-cluster \
  --services ludo-production-frontend \
  --query 'services[0].events[0:5]'

# Check task status
aws ecs list-tasks \
  --cluster ludo-production-cluster \
  --service-name ludo-production-frontend

# View task logs
aws logs tail /ecs/ludo-production-frontend --follow
```

#### Health Check Failures

```bash
# Test health endpoint directly
curl -v https://production-alb-dns/health

# Check target group health
aws elbv2 describe-target-health \
  --target-group-arn arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/ludo-production-frontend/abc123
```

#### Performance Issues

```bash
# View CloudWatch metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/ECS \
  --metric-name CPUUtilization \
  --dimensions Name=ServiceName,Value=ludo-production-frontend \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Average
```

## Maintenance

### Regular Tasks

#### Weekly
- Review CloudWatch alarms and metrics
- Check for security updates in base images
- Monitor cost and usage reports

#### Monthly
- Review and rotate access keys
- Update dependencies and base images
- Performance and capacity planning review

#### Quarterly
- Disaster recovery testing
- Security audit and penetration testing
- Cost optimization review

### Updates

```bash
# Update Terraform modules
cd infra/terraform
terraform plan
terraform apply

# Update application
# (Use GitHub Actions workflow or manual deployment)

# Update base images
docker pull node:18-alpine
docker pull nginx:alpine
```

## Support

For technical support or questions:

1. **Check Logs**: CloudWatch logs for application errors
2. **Check Metrics**: CloudWatch dashboards for performance issues
3. **GitHub Issues**: Report bugs or feature requests
4. **Documentation**: This guide and inline code comments

---

**Generated by The System DevOps Engineer**
**Version**: 1.0.0
**Last Updated**: $(date)