# Variables for compute module

variable "project_name" {
  description = "Name of the project"
  type        = string
}

variable "environment" {
  description = "Environment (staging/production)"
  type        = string
}

variable "vpc_id" {
  description = "ID of the VPC"
  type        = string
}

variable "public_subnets" {
  description = "List of public subnet IDs"
  type        = list(string)
}

variable "private_subnets" {
  description = "List of private subnet IDs"
  type        = list(string)
}

variable "alb_security_group_id" {
  description = "ID of the ALB security group"
  type        = string
}

variable "ecs_security_group_id" {
  description = "ID of the ECS security group"
  type        = string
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

variable "frontend_auto_scaling" {
  description = "Frontend auto-scaling configuration"
  type = object({
    min_capacity        = number
    max_capacity        = number
    cpu_target          = number
    memory_target       = number
    scale_up_cooldown   = number
    scale_down_cooldown = number
  })
  default = {
    min_capacity        = 2
    max_capacity        = 10
    cpu_target          = 70
    memory_target       = 80
    scale_up_cooldown   = 300
    scale_down_cooldown = 300
  }
}

variable "ssl_certificate_arn" {
  description = "SSL certificate ARN"
  type        = string
  default     = null
}

variable "enable_deletion_protection" {
  description = "Enable deletion protection for load balancer"
  type        = bool
  default     = true
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

variable "ecr_repository_url" {
  description = "ECR repository URL"
  type        = string
}

variable "tags" {
  description = "Common tags for all resources"
  type        = map(string)
  default     = {}
}