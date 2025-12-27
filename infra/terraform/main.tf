# Main Terraform Configuration
# Project: ludo - Minimalist Digital Ludo Game

terraform {
  required_version = ">= 1.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "ludo-terraform-state"
    key            = "state/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "ludo-terraform-locks"
  }
}

locals {
  common_tags = {
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "terraform"
    Application = "ludo-game"
  }
}

# Networking Module
module "networking" {
  source = "./modules/networking"

  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr

  tags = local.common_tags
}

# Storage Module (S3, CloudFront)
module "storage" {
  source = "./modules/storage"

  project_name = var.project_name
  environment  = var.environment
  domain_name  = var.domain_name

  tags = local.common_tags
}

# Compute Module (ECS Fargate)
module "compute" {
  source = "./modules/compute"

  project_name     = var.project_name
  environment      = var.environment
  vpc_id           = module.networking.vpc_id
  public_subnets   = module.networking.public_subnet_ids
  private_subnets  = module.networking.private_subnet_ids
  alb_security_group_id = module.networking.alb_security_group_id

  frontend_image   = var.frontend_image
  ecr_repository_url = module.storage.ecr_repository_url

  tags = local.common_tags

  depends_on = [module.networking, module.storage]
}

# DNS and SSL
module "dns" {
  source = "./modules/dns"

  project_name = var.project_name
  environment  = var.environment
  domain_name  = var.domain_name
  alb_dns_name = module.compute.alb_dns_name
  alb_zone_id  = module.compute.alb_zone_id
  cloudfront_domain_name = module.storage.cloudfront_domain_name
  cloudfront_zone_id = module.storage.cloudfront_zone_id

  tags = local.common_tags

  depends_on = [module.compute, module.storage]
}

# Monitoring
module "monitoring" {
  source = "./modules/monitoring"

  project_name = var.project_name
  environment  = var.environment
  alb_arn_suffix = module.compute.alb_arn_suffix
  ecs_cluster_name = module.compute.ecs_cluster_name
  ecs_service_name = module.compute.ecs_service_name

  tags = local.common_tags

  depends_on = [module.compute]
}

# Security (WAF)
module "security" {
  source = "./modules/security"

  project_name = var.project_name
  environment  = var.environment
  alb_arn      = module.compute.alb_arn

  tags = local.common_tags

  depends_on = [module.compute]
}