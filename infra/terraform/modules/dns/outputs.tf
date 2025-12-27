# Outputs for DNS module

output "hosted_zone_id" {
  description = "ID of the Route53 hosted zone"
  value       = var.domain_name != "" ? aws_route53_zone.main[0].zone_id : ""
}

output "hosted_zone_name_servers" {
  description = "Name servers for the hosted zone"
  value       = var.domain_name != "" ? aws_route53_zone.main[0].name_servers : []
}

output "certificate_arn" {
  description = "ARN of the SSL certificate"
  value       = var.domain_name != "" ? aws_acm_certificate_validation.main[0].certificate_arn : ""
}

output "certificate_domain_validation_options" {
  description = "Domain validation options for the certificate"
  value       = var.domain_name != "" ? aws_acm_certificate.main[0].domain_validation_options : []
}

output "app_fqdn" {
  description = "FQDN for the application"
  value       = var.domain_name != "" ? (var.environment == "production" ? var.domain_name : "${var.environment}.${var.domain_name}") : ""
}

output "cdn_fqdn" {
  description = "FQDN for the CDN"
  value       = var.domain_name != "" ? (var.environment == "production" ? "cdn.${var.domain_name}" : "cdn-${var.environment}.${var.domain_name}") : ""
}

output "api_fqdn" {
  description = "FQDN for the API"
  value       = var.domain_name != "" ? (var.environment == "production" ? "api.${var.domain_name}" : "api-${var.environment}.${var.domain_name}") : ""
}

output "health_check_id" {
  description = "ID of the Route53 health check"
  value       = var.domain_name != "" && var.environment == "production" ? aws_route53_health_check.main[0].id : ""
}