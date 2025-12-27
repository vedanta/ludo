#!/bin/bash
set -e

# Ludo Game Rollback Script
# Usage: ./rollback.sh [environment] [version]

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

verify_rollback_target() {
    local version=$1
    local image_tag=${version#v}  # Remove 'v' prefix if present

    log_info "Verifying rollback target exists: ${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"

    if aws ecr describe-images \
        --repository-name "$IMAGE_NAME" \
        --image-ids imageTag="$image_tag" \
        --region "$AWS_REGION" &> /dev/null; then
        log_success "Rollback target verified: ${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"
        echo "$image_tag"
    else
        log_error "Rollback target not found: ${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"
        log_info "Available versions:"
        aws ecr list-images --repository-name "$IMAGE_NAME" --region "$AWS_REGION" \
            --query 'imageIds[?imageTag!=`latest`].imageTag' --output table || true
        exit 1
    fi
}

get_current_deployment_info() {
    log_info "Getting current deployment information..."

    # Get current task definition
    local current_task_def=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0].taskDefinition' \
        --output text 2>/dev/null || echo "")

    if [ -n "$current_task_def" ] && [ "$current_task_def" != "None" ]; then
        # Get current image
        local current_image=$(aws ecs describe-task-definition \
            --task-definition "$current_task_def" \
            --region "$AWS_REGION" \
            --query 'taskDefinition.containerDefinitions[0].image' \
            --output text 2>/dev/null || echo "")

        log_info "Current deployment:"
        log_info "  Task Definition: $current_task_def"
        log_info "  Image: $current_image"

        # Extract current version from image
        local current_version=$(echo "$current_image" | awk -F':' '{print $2}')
        echo "CURRENT_VERSION=$current_version"
    else
        log_warning "Could not get current deployment information"
    fi
}

confirm_rollback() {
    local environment=$1
    local version=$2
    local current_version=$3

    echo ""
    echo "======================================"
    echo "         ROLLBACK CONFIRMATION"
    echo "======================================"
    echo "Environment:      $environment"
    echo "Current Version:  $current_version"
    echo "Rollback to:      $version"
    echo "Cluster:          $CLUSTER_NAME"
    echo "Service:          $SERVICE_NAME"
    echo "======================================"
    echo ""

    if [ "$environment" = "production" ]; then
        log_warning "This is a PRODUCTION rollback!"
        echo ""
    fi

    read -p "Are you sure you want to proceed with the rollback? (yes/no): " confirm

    if [ "$confirm" != "yes" ]; then
        log_info "Rollback cancelled by user"
        exit 0
    fi
}

create_rollback_task_definition() {
    local image_tag=$1
    local rollback_image="${ECR_REGISTRY}/${IMAGE_NAME}:${image_tag}"

    log_info "Creating rollback task definition with image: $rollback_image"

    # Get current task definition as template
    local template_task_def=$(aws ecs describe-task-definition \
        --task-definition "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'taskDefinition' 2>/dev/null || echo "{}")

    if [ "$template_task_def" = "{}" ]; then
        log_error "Failed to get template task definition for $SERVICE_NAME"
        exit 1
    fi

    # Create rollback task definition
    echo "$template_task_def" | jq \
        --arg IMAGE "$rollback_image" \
        '.containerDefinitions[0].image = $IMAGE |
         del(.taskDefinitionArn) |
         del(.revision) |
         del(.status) |
         del(.requiresAttributes) |
         del(.placementConstraints) |
         del(.compatibilities) |
         del(.registeredAt) |
         del(.registeredBy)' > "/tmp/${SERVICE_NAME}-rollback-task-definition.json"

    # Register rollback task definition
    local rollback_task_def_arn=$(aws ecs register-task-definition \
        --cli-input-json "file:///tmp/${SERVICE_NAME}-rollback-task-definition.json" \
        --region "$AWS_REGION" \
        --query 'taskDefinition.taskDefinitionArn' \
        --output text)

    if [ -z "$rollback_task_def_arn" ]; then
        log_error "Failed to register rollback task definition"
        exit 1
    fi

    log_success "Rollback task definition registered: $rollback_task_def_arn"
    echo "ROLLBACK_TASK_DEFINITION=$rollback_task_def_arn"
}

execute_rollback() {
    local rollback_task_def_arn=$1

    log_info "Executing rollback deployment..."

    # Update ECS service with rollback task definition
    aws ecs update-service \
        --cluster "$CLUSTER_NAME" \
        --service "$SERVICE_NAME" \
        --task-definition "$rollback_task_def_arn" \
        --region "$AWS_REGION" > /dev/null

    log_success "Rollback deployment initiated"
}

wait_for_rollback() {
    log_info "Waiting for rollback to complete (this may take several minutes)..."

    if timeout 900 aws ecs wait services-stable \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION"; then
        log_success "Rollback completed successfully"
    else
        log_error "Rollback did not stabilize within 15 minutes"
        exit 1
    fi
}

verify_rollback() {
    log_info "Verifying rollback..."

    # Get updated service information
    local current_task_def=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0].taskDefinition' \
        --output text)

    local current_image=$(aws ecs describe-task-definition \
        --task-definition "$current_task_def" \
        --region "$AWS_REGION" \
        --query 'taskDefinition.containerDefinitions[0].image' \
        --output text)

    log_info "Rollback verification:"
    log_info "  Task Definition: $current_task_def"
    log_info "  Image: $current_image"

    # Extract version from image
    local current_version=$(echo "$current_image" | awk -F':' '{print $2}')
    echo "ROLLBACK_VERSION=$current_version"
}

run_health_checks() {
    log_info "Running post-rollback health checks..."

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
    log_info "Running post-rollback smoke tests..."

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

    # Test 2: Basic functionality
    log_info "Testing basic functionality..."
    if curl -f -s -I "$base_url/assets" | grep -q "200\|301\|302"; then
        log_success "Assets test passed"
    else
        log_warning "Assets test failed"
    fi

    log_success "Post-rollback smoke tests completed"
}

print_rollback_summary() {
    local environment=$1
    local version=$2
    local rollback_version=$3

    echo ""
    echo "======================================"
    echo "         ROLLBACK SUMMARY"
    echo "======================================"
    echo "Environment:       $environment"
    echo "Target Version:    $version"
    echo "Rollback Version:  $rollback_version"
    echo "Cluster:           $CLUSTER_NAME"
    echo "Service:           $SERVICE_NAME"
    echo "Region:            $AWS_REGION"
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

    echo "Running Tasks:     $running_count/$desired_count"

    # Get ALB URL
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text 2>/dev/null || echo "")

    if [ -n "$alb_dns" ] && [ "$alb_dns" != "None" ]; then
        echo "Application URL:   https://$alb_dns"
    fi

    echo "======================================"
}

# Main script
main() {
    local environment=${1:-""}
    local version=${2:-""}

    if [ -z "$environment" ] || [ -z "$version" ]; then
        echo "Usage: $0 [environment] [version]"
        echo "  environment: staging or production"
        echo "  version:     Version to rollback to (e.g., v1.0.0 or 1.0.0)"
        echo ""
        echo "Examples:"
        echo "  $0 staging v1.0.0"
        echo "  $0 production 1.0.0"
        exit 1
    fi

    echo "======================================"
    echo "       LUDO GAME ROLLBACK SCRIPT"
    echo "======================================"
    echo "Environment: $environment"
    echo "Version:     $version"
    echo "======================================"
    echo ""

    # Check prerequisites
    check_prerequisites

    # Set environment configuration
    get_environment_config "$environment"

    # Verify rollback target
    image_tag=$(verify_rollback_target "$version")

    # Get current deployment info
    current_info=$(get_current_deployment_info)
    current_version=$(echo "$current_info" | grep "CURRENT_VERSION=" | cut -d'=' -f2 || echo "unknown")

    # Confirm rollback
    confirm_rollback "$environment" "$version" "$current_version"

    # Create rollback task definition
    rollback_result=$(create_rollback_task_definition "$image_tag")
    rollback_task_def=$(echo "$rollback_result" | grep "ROLLBACK_TASK_DEFINITION=" | cut -d'=' -f2)

    # Execute rollback
    execute_rollback "$rollback_task_def"

    # Wait for rollback completion
    wait_for_rollback

    # Verify rollback
    rollback_verification=$(verify_rollback)
    rollback_version=$(echo "$rollback_verification" | grep "ROLLBACK_VERSION=" | cut -d'=' -f2 || echo "unknown")

    # Run health checks
    if ! run_health_checks; then
        log_error "Post-rollback health checks failed"
        exit 1
    fi

    # Run smoke tests
    run_smoke_tests

    # Print summary
    print_rollback_summary "$environment" "$version" "$rollback_version"

    log_success "Rollback completed successfully!"
}

# Run main function
main "$@"