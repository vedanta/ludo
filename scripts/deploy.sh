#!/bin/bash
set -e

# Ludo Game Deployment Script
# Usage: ./deploy.sh [environment] [image_tag]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Configuration
PROJECT_NAME="ludo"
AWS_REGION="us-east-1"
ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com"
IMAGE_NAME="ludo-frontend"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is required but not installed."
        exit 1
    fi

    # Check if jq is installed
    if ! command -v jq &> /dev/null; then
        log_error "jq is required but not installed."
        exit 1
    fi

    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is required but not installed."
        exit 1
    fi

    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS credentials not configured or invalid."
        exit 1
    fi

    log_success "All prerequisites met"
}

get_environment_config() {
    local env=$1

    case $env in
        "staging")
            CLUSTER_NAME="${PROJECT_NAME}-staging-cluster"
            SERVICE_NAME="${PROJECT_NAME}-staging-frontend"
            ALB_NAME="${PROJECT_NAME}-staging-alb"
            ;;
        "production")
            CLUSTER_NAME="${PROJECT_NAME}-production-cluster"
            SERVICE_NAME="${PROJECT_NAME}-production-frontend"
            ALB_NAME="${PROJECT_NAME}-production-alb"
            ;;
        *)
            log_error "Invalid environment: $env. Must be 'staging' or 'production'"
            exit 1
            ;;
    esac
}

verify_image_exists() {
    local image_tag=$1

    log_info "Verifying image exists: ${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"

    if aws ecr describe-images \
        --repository-name "$IMAGE_NAME" \
        --image-ids imageTag="$image_tag" \
        --region "$AWS_REGION" &> /dev/null; then
        log_success "Image verified: ${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"
    else
        log_error "Image not found: ${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"
        log_info "Available images:"
        aws ecr list-images --repository-name "$IMAGE_NAME" --region "$AWS_REGION" \
            --query 'imageIds[*].imageTag' --output table || true
        exit 1
    fi
}

backup_current_deployment() {
    log_info "Creating backup of current deployment..."

    local current_task_def=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0].taskDefinition' \
        --output text 2>/dev/null || echo "")

    if [ -n "$current_task_def" ] && [ "$current_task_def" != "None" ]; then
        echo "$current_task_def" > "/tmp/${SERVICE_NAME}-backup.txt"
        log_success "Backup saved: $current_task_def"
        echo "BACKUP_TASK_DEFINITION=$current_task_def"
    else
        log_warning "No existing deployment found to backup"
    fi
}

update_task_definition() {
    local image_tag=$1
    local new_image="${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"

    log_info "Updating task definition with image: $new_image"

    # Get current task definition
    local task_definition=$(aws ecs describe-task-definition \
        --task-definition "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'taskDefinition' 2>/dev/null || echo "{}")

    if [ "$task_definition" = "{}" ]; then
        log_error "Failed to get current task definition for $SERVICE_NAME"
        exit 1
    fi

    # Update image URI and clean up the task definition
    echo "$task_definition" | jq \
        --arg IMAGE "$new_image" \
        '.containerDefinitions[0].image = $IMAGE |
         del(.taskDefinitionArn) |
         del(.revision) |
         del(.status) |
         del(.requiresAttributes) |
         del(.placementConstraints) |
         del(.compatibilities) |
         del(.registeredAt) |
         del(.registeredBy)' > "/tmp/${SERVICE_NAME}-task-definition.json"

    # Register new task definition
    local new_task_def_arn=$(aws ecs register-task-definition \
        --cli-input-json "file:///tmp/${SERVICE_NAME}-task-definition.json" \
        --region "$AWS_REGION" \
        --query 'taskDefinition.taskDefinitionArn' \
        --output text)

    if [ -z "$new_task_def_arn" ]; then
        log_error "Failed to register new task definition"
        exit 1
    fi

    log_success "New task definition registered: $new_task_def_arn"
    echo "NEW_TASK_DEFINITION=$new_task_def_arn"
}

deploy_to_ecs() {
    local new_task_def_arn=$1

    log_info "Updating ECS service: $SERVICE_NAME"

    aws ecs update-service \
        --cluster "$CLUSTER_NAME" \
        --service "$SERVICE_NAME" \
        --task-definition "$new_task_def_arn" \
        --region "$AWS_REGION" > /dev/null

    log_success "ECS service update initiated"
}

wait_for_deployment() {
    log_info "Waiting for deployment to stabilize (this may take several minutes)..."

    if timeout 1200 aws ecs wait services-stable \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION"; then
        log_success "Deployment stabilized successfully"
    else
        log_error "Deployment did not stabilize within 20 minutes"
        exit 1
    fi
}

run_health_checks() {
    log_info "Running health checks..."

    # Get ALB DNS name
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text 2>/dev/null || echo "")

    if [ -z "$alb_dns" ] || [ "$alb_dns" = "None" ]; then
        log_warning "Could not get ALB DNS name for health checks"
        return 0
    fi

    local health_url="https://$alb_dns/health"
    log_info "Testing health endpoint: $health_url"

    # Retry health check
    local max_attempts=10
    local attempt=1

    while [ $attempt -le $max_attempts ]; do
        if curl -f -s "$health_url" > /dev/null 2>&1; then
            log_success "Health check passed on attempt $attempt"
            return 0
        else
            log_info "Health check failed (attempt $attempt/$max_attempts), retrying in 30s..."
            if [ $attempt -eq $max_attempts ]; then
                log_error "Health check failed after $max_attempts attempts"
                return 1
            fi
            sleep 30
            ((attempt++))
        fi
    done
}

run_smoke_tests() {
    log_info "Running smoke tests..."

    # Get ALB DNS name
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text 2>/dev/null || echo "")

    if [ -z "$alb_dns" ] || [ "$alb_dns" = "None" ]; then
        log_warning "Could not get ALB DNS name for smoke tests"
        return 0
    fi

    local base_url="https://$alb_dns"

    # Test 1: Homepage
    log_info "Testing homepage..."
    if curl -f -s "$base_url" | grep -q "ludo"; then
        log_success "Homepage test passed"
    else
        log_warning "Homepage test failed"
    fi

    # Test 2: Response time
    log_info "Testing response time..."
    local response_time=$(curl -o /dev/null -s -w '%{time_total}' "$base_url" 2>/dev/null || echo "0")
    if (( $(echo "$response_time < 3.0" | bc -l 2>/dev/null || echo "0") )); then
        log_success "Response time test passed (${response_time}s)"
    else
        log_warning "Response time test warning: ${response_time}s > 3.0s"
    fi

    log_success "Smoke tests completed"
}

print_deployment_summary() {
    local environment=$1
    local image_tag=$2

    echo ""
    echo "======================================"
    echo "         DEPLOYMENT SUMMARY"
    echo "======================================"
    echo "Environment:     $environment"
    echo "Image Tag:       $image_tag"
    echo "Cluster:         $CLUSTER_NAME"
    echo "Service:         $SERVICE_NAME"
    echo "Region:          $AWS_REGION"
    echo ""

    # Get service status
    local running_count=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0].runningCount' \
        --output text 2>/dev/null || echo "0")

    local desired_count=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0].desiredCount' \
        --output text 2>/dev/null || echo "0")

    echo "Running Tasks:   $running_count/$desired_count"

    # Get ALB URL
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text 2>/dev/null || echo "")

    if [ -n "$alb_dns" ] && [ "$alb_dns" != "None" ]; then
        echo "Application URL: https://$alb_dns"
    fi

    echo "======================================"
}

# Main script
main() {
    local environment=${1:-"staging"}
    local image_tag=${2:-"latest"}

    echo "======================================"
    echo "      LUDO GAME DEPLOYMENT SCRIPT"
    echo "======================================"
    echo "Environment: $environment"
    echo "Image Tag:   $image_tag"
    echo "======================================"
    echo ""

    # Check prerequisites
    check_prerequisites

    # Set environment configuration
    get_environment_config "$environment"

    # Verify image exists
    verify_image_exists "$image_tag"

    # Create backup
    backup_current_deployment

    # Update task definition
    new_task_def=$(update_task_definition "$image_tag" | grep "NEW_TASK_DEFINITION=" | cut -d'=' -f2)

    # Deploy to ECS
    deploy_to_ecs "$new_task_def"

    # Wait for deployment
    wait_for_deployment

    # Run health checks
    if ! run_health_checks; then
        log_error "Health checks failed"
        exit 1
    fi

    # Run smoke tests
    run_smoke_tests

    # Print summary
    print_deployment_summary "$environment" "$image_tag"

    log_success "Deployment completed successfully!"
}

# Handle script arguments
if [ "$#" -eq 0 ]; then
    echo "Usage: $0 [environment] [image_tag]"
    echo "  environment: staging or production (default: staging)"
    echo "  image_tag:   Docker image tag (default: latest)"
    echo ""
    echo "Examples:"
    echo "  $0 staging latest"
    echo "  $0 production v1.0.0"
    exit 0
fi

# Run main function
main "$@"