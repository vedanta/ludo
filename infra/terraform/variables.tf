# Variables for Ludo Infrastructure

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "ludo"
}

variable "environment" {
  description = "Environment (staging/production)"
  type        = string
  validation {
    condition     = contains(["staging", "production"], var.environment)
    error_message = "Environment must be staging or production."
  }
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "vpc_cidr" {
  description = "VPC CIDR block"
  type        = string
  default     = "10.0.0.0/16"
}

variable "domain_name" {
  description = "Domain name for the application"
  type        = string
  default     = "ludo-game.com"
}

variable "frontend_image" {
  description = "Frontend Docker image"
  type        = string
}

variable "frontend_cpu" {
  description = "Frontend container CPU units"
  type        = number
  default     = 256
}

variable "frontend_memory" {
  description = "Frontend container memory (MB)"
  type        = number
  default     = 512
}

variable "frontend_replicas" {
  description = "Number of frontend container replicas"
  type        = number
  default     = 2
}

variable "enable_waf" {
  description = "Enable AWS WAF"
  type        = bool
  default     = true
}

variable "ssl_certificate_arn" {
  description = "SSL certificate ARN (optional, will create if not provided)"
  type        = string
  default     = null
}

variable "enable_cloudfront" {
  description = "Enable CloudFront CDN"
  type        = bool
  default     = true
}

# Monitoring variables
variable "enable_detailed_monitoring" {
  description = "Enable detailed CloudWatch monitoring"
  type        = bool
  default     = true
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

# Auto-scaling variables
variable "frontend_auto_scaling" {
  description = "Frontend auto-scaling configuration"
  type = object({
    min_capacity     = number
    max_capacity     = number
    cpu_target       = number
    memory_target    = number
    scale_up_cooldown   = number
    scale_down_cooldown = number
  })
  default = {
    min_capacity     = 2
    max_capacity     = 10
    cpu_target       = 70
    memory_target    = 80
    scale_up_cooldown   = 300
    scale_down_cooldown = 300
  }
}

# Security variables
variable "allowed_cidr_blocks" {
  description = "CIDR blocks allowed to access the application"
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "enable_deletion_protection" {
  description = "Enable deletion protection for critical resources"
  type        = bool
  default     = true
}