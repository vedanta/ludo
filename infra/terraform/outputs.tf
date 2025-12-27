# Output values for Ludo Infrastructure

# Networking outputs
output "vpc_id" {
  description = "ID of the VPC"
  value       = module.networking.vpc_id
}

output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value       = module.networking.public_subnet_ids
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value       = module.networking.private_subnet_ids
}

# Load Balancer outputs
output "alb_dns_name" {
  description = "DNS name of the Application Load Balancer"
  value       = module.compute.alb_dns_name
}

output "alb_arn" {
  description = "ARN of the Application Load Balancer"
  value       = module.compute.alb_arn
}

# ECS outputs
output "ecs_cluster_name" {
  description = "Name of the ECS cluster"
  value       = module.compute.ecs_cluster_name
}

output "ecs_service_name" {
  description = "Name of the ECS service"
  value       = module.compute.ecs_service_name
}

# ECR outputs
output "ecr_repository_url" {
  description = "URL of the ECR repository"
  value       = module.storage.ecr_repository_url
}

# S3 outputs
output "s3_bucket_name" {
  description = "Name of the S3 bucket"
  value       = module.storage.s3_bucket_name
}

output "s3_bucket_domain_name" {
  description = "Domain name of the S3 bucket"
  value       = module.storage.s3_bucket_domain_name
}

# CloudFront outputs
output "cloudfront_distribution_id" {
  description = "ID of the CloudFront distribution"
  value       = module.storage.cloudfront_distribution_id
}

output "cloudfront_domain_name" {
  description = "Domain name of the CloudFront distribution"
  value       = module.storage.cloudfront_domain_name
}

# DNS outputs
output "domain_name" {
  description = "Domain name of the application"
  value       = var.domain_name
}

output "hosted_zone_id" {
  description = "ID of the Route53 hosted zone"
  value       = module.dns.hosted_zone_id
}

# SSL Certificate outputs
output "ssl_certificate_arn" {
  description = "ARN of the SSL certificate"
  value       = module.dns.certificate_arn
}

# Monitoring outputs
output "cloudwatch_log_group_name" {
  description = "Name of the CloudWatch log group"
  value       = module.monitoring.log_group_name
}

output "cloudwatch_dashboard_url" {
  description = "URL of the CloudWatch dashboard"
  value       = module.monitoring.dashboard_url
}

# Security outputs
output "waf_web_acl_arn" {
  description = "ARN of the WAF Web ACL"
  value       = module.security.waf_web_acl_arn
}

# Application URLs
output "application_url" {
  description = "URL to access the application"
  value       = var.environment == "production" ? "https://${var.domain_name}" : "https://${var.environment}.${var.domain_name}"
}

output "cdn_url" {
  description = "CDN URL for static assets"
  value       = "https://${module.storage.cloudfront_domain_name}"
}

# Infrastructure summary
output "infrastructure_summary" {
  description = "Summary of deployed infrastructure"
  value = {
    environment    = var.environment
    region        = var.aws_region
    vpc_cidr      = var.vpc_cidr
    frontend_image = var.frontend_image
    domain_name   = var.domain_name
    alb_dns_name  = module.compute.alb_dns_name
    ecr_repository = module.storage.ecr_repository_url
    s3_bucket     = module.storage.s3_bucket_name
    cloudfront_id = module.storage.cloudfront_distribution_id
  }
}