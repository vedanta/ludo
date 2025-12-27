#!/bin/bash
set -e

# Ludo Game Deployment Verification Script
# Usage: ./verify-deployment.sh [environment]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Configuration
PROJECT_NAME="ludo"
AWS_REGION="us-east-1"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Verification results
CHECKS_PASSED=0
CHECKS_FAILED=0
CHECKS_WARNINGS=0

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[PASS]${NC} $1"
    ((CHECKS_PASSED++))
}

log_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
    ((CHECKS_WARNINGS++))
}

log_error() {
    echo -e "${RED}[FAIL]${NC} $1"
    ((CHECKS_FAILED++))
}

get_environment_config() {
    local env=$1

    case $env in
        "staging")
            CLUSTER_NAME="${PROJECT_NAME}-staging-cluster"
            SERVICE_NAME="${PROJECT_NAME}-staging-frontend"
            ALB_NAME="${PROJECT_NAME}-staging-alb"
            EXPECTED_DOMAIN="staging.ludo-game.com"
            MIN_HEALTHY_TASKS=1
            ;;
        "production")
            CLUSTER_NAME="${PROJECT_NAME}-production-cluster"
            SERVICE_NAME="${PROJECT_NAME}-production-frontend"
            ALB_NAME="${PROJECT_NAME}-production-alb"
            EXPECTED_DOMAIN="ludo-game.com"
            MIN_HEALTHY_TASKS=2
            ;;
        *)
            log_error "Invalid environment: $env. Must be 'staging' or 'production'"
            exit 1
            ;;
    esac
}

verify_aws_connectivity() {
    echo ""
    log_info "=== Verifying AWS Connectivity ==="

    if aws sts get-caller-identity &> /dev/null; then
        local account_id=$(aws sts get-caller-identity --query 'Account' --output text)
        log_success "AWS connectivity verified (Account: $account_id)"
    else
        log_error "AWS connectivity failed - check credentials"
        return 1
    fi
}

verify_infrastructure() {
    echo ""
    log_info "=== Verifying Infrastructure Components ==="

    # Check if ECS cluster exists
    if aws ecs describe-clusters --clusters "$CLUSTER_NAME" --region "$AWS_REGION" &> /dev/null; then
        local cluster_status=$(aws ecs describe-clusters \
            --clusters "$CLUSTER_NAME" \
            --region "$AWS_REGION" \
            --query 'clusters[0].status' \
            --output text)

        if [ "$cluster_status" = "ACTIVE" ]; then
            log_success "ECS cluster is active: $CLUSTER_NAME"
        else
            log_error "ECS cluster is not active: $cluster_status"
        fi
    else
        log_error "ECS cluster not found: $CLUSTER_NAME"
    fi

    # Check if ALB exists
    if aws elbv2 describe-load-balancers --names "$ALB_NAME" --region "$AWS_REGION" &> /dev/null; then
        local alb_state=$(aws elbv2 describe-load-balancers \
            --names "$ALB_NAME" \
            --region "$AWS_REGION" \
            --query 'LoadBalancers[0].State.Code' \
            --output text)

        if [ "$alb_state" = "active" ]; then
            log_success "Application Load Balancer is active: $ALB_NAME"
        else
            log_error "Application Load Balancer is not active: $alb_state"
        fi
    else
        log_error "Application Load Balancer not found: $ALB_NAME"
    fi
}

verify_service_deployment() {
    echo ""
    log_info "=== Verifying Service Deployment ==="

    # Check if ECS service exists
    local service_info=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0]' 2>/dev/null || echo "{}")

    if [ "$service_info" = "{}" ]; then
        log_error "ECS service not found: $SERVICE_NAME"
        return 1
    fi

    # Check service status
    local service_status=$(echo "$service_info" | jq -r '.status')
    if [ "$service_status" = "ACTIVE" ]; then
        log_success "ECS service is active: $SERVICE_NAME"
    else
        log_error "ECS service is not active: $service_status"
    fi

    # Check deployment status
    local deployment_status=$(echo "$service_info" | jq -r '.deployments[0].status')
    if [ "$deployment_status" = "PRIMARY" ]; then
        log_success "Primary deployment is active"
    else
        log_warning "Deployment status: $deployment_status"
    fi

    # Check task counts
    local running_count=$(echo "$service_info" | jq -r '.runningCount')
    local desired_count=$(echo "$service_info" | jq -r '.desiredCount')
    local pending_count=$(echo "$service_info" | jq -r '.pendingCount')

    log_info "Task counts: Running=$running_count, Desired=$desired_count, Pending=$pending_count"

    if [ "$running_count" -eq "$desired_count" ]; then
        log_success "All desired tasks are running"
    else
        log_warning "Task count mismatch: $running_count running, $desired_count desired"
    fi

    if [ "$running_count" -ge "$MIN_HEALTHY_TASKS" ]; then
        log_success "Minimum healthy tasks requirement met ($running_count >= $MIN_HEALTHY_TASKS)"
    else
        log_error "Not enough healthy tasks: $running_count < $MIN_HEALTHY_TASKS"
    fi

    # Check for recent deployment events
    local latest_event=$(aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --region "$AWS_REGION" \
        --query 'services[0].events[0].message' \
        --output text 2>/dev/null || echo "")

    if [ -n "$latest_event" ]; then
        log_info "Latest service event: $latest_event"
    fi
}

verify_task_health() {
    echo ""
    log_info "=== Verifying Task Health ==="

    # Get running tasks
    local task_arns=$(aws ecs list-tasks \
        --cluster "$CLUSTER_NAME" \
        --service-name "$SERVICE_NAME" \
        --desired-status "RUNNING" \
        --region "$AWS_REGION" \
        --query 'taskArns[*]' \
        --output text)

    if [ -z "$task_arns" ] || [ "$task_arns" = "None" ]; then
        log_error "No running tasks found"
        return 1
    fi

    # Check each task
    local healthy_tasks=0
    local total_tasks=0

    for task_arn in $task_arns; do
        ((total_tasks++))

        local task_info=$(aws ecs describe-tasks \
            --cluster "$CLUSTER_NAME" \
            --tasks "$task_arn" \
            --region "$AWS_REGION" \
            --query 'tasks[0]')

        local task_status=$(echo "$task_info" | jq -r '.lastStatus')
        local health_status=$(echo "$task_info" | jq -r '.healthStatus // "UNKNOWN"')

        log_info "Task ${total_tasks}: Status=$task_status, Health=$health_status"

        if [ "$task_status" = "RUNNING" ] && [ "$health_status" = "HEALTHY" ]; then
            ((healthy_tasks++))
        fi
    done

    if [ $healthy_tasks -eq $total_tasks ]; then
        log_success "All tasks are healthy ($healthy_tasks/$total_tasks)"
    else
        log_warning "Some tasks are not healthy: $healthy_tasks/$total_tasks"
    fi
}

verify_load_balancer_health() {
    echo ""
    log_info "=== Verifying Load Balancer Health ==="

    # Get target group ARNs
    local target_groups=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].LoadBalancerArn' \
        --output text)

    if [ -z "$target_groups" ] || [ "$target_groups" = "None" ]; then
        log_error "Could not get load balancer ARN"
        return 1
    fi

    # Get all target groups for this ALB
    local tg_arns=$(aws elbv2 describe-target-groups \
        --load-balancer-arn "$target_groups" \
        --region "$AWS_REGION" \
        --query 'TargetGroups[*].TargetGroupArn' \
        --output text)

    local healthy_targets=0
    local total_targets=0

    for tg_arn in $tg_arns; do
        local target_health=$(aws elbv2 describe-target-health \
            --target-group-arn "$tg_arn" \
            --region "$AWS_REGION" \
            --query 'TargetHealthDescriptions[*].TargetHealth.State' \
            --output text)

        for state in $target_health; do
            ((total_targets++))
            if [ "$state" = "healthy" ]; then
                ((healthy_targets++))
            fi
        done
    done

    log_info "Target health: $healthy_targets healthy out of $total_targets total"

    if [ $healthy_targets -eq $total_targets ] && [ $total_targets -gt 0 ]; then
        log_success "All load balancer targets are healthy"
    elif [ $healthy_targets -gt 0 ]; then
        log_warning "Some targets are unhealthy: $healthy_targets/$total_targets"
    else
        log_error "No healthy targets found"
    fi
}

verify_application_endpoint() {
    echo ""
    log_info "=== Verifying Application Endpoint ==="

    # Get ALB DNS name
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text)

    if [ -z "$alb_dns" ] || [ "$alb_dns" = "None" ]; then
        log_error "Could not get ALB DNS name"
        return 1
    fi

    local app_url="https://$alb_dns"
    log_info "Testing application endpoint: $app_url"

    # Test health endpoint
    if curl -f -s --max-time 10 "${app_url}/health" > /dev/null; then
        log_success "Health endpoint is responding"
    else
        log_warning "Health endpoint is not responding"
    fi

    # Test main application
    if curl -f -s --max-time 15 "$app_url" > /dev/null; then
        log_success "Main application endpoint is responding"

        # Check response time
        local response_time=$(curl -o /dev/null -s -w '%{time_total}' --max-time 30 "$app_url")
        if (( $(echo "$response_time < 3.0" | bc -l 2>/dev/null || echo "0") )); then
            log_success "Response time is acceptable: ${response_time}s"
        else
            log_warning "Response time is slow: ${response_time}s"
        fi
    else
        log_error "Main application endpoint is not responding"
    fi

    # Test custom domain if configured
    if [ -n "$EXPECTED_DOMAIN" ]; then
        local domain_url="https://$EXPECTED_DOMAIN"
        log_info "Testing custom domain: $domain_url"

        if curl -f -s --max-time 15 "$domain_url" > /dev/null; then
            log_success "Custom domain is responding"
        else
            log_warning "Custom domain is not responding (may not be configured yet)"
        fi
    fi
}

verify_monitoring() {
    echo ""
    log_info "=== Verifying Monitoring Setup ==="

    # Check if CloudWatch log group exists
    local log_group_name="/ecs/${PROJECT_NAME}-${ENVIRONMENT}-frontend"
    if aws logs describe-log-groups \
        --log-group-name-prefix "$log_group_name" \
        --region "$AWS_REGION" | jq -r '.logGroups[] | select(.logGroupName == "'$log_group_name'")' | grep -q logGroupName; then
        log_success "CloudWatch log group exists: $log_group_name"
    else
        log_warning "CloudWatch log group not found: $log_group_name"
    fi

    # Check for recent log entries
    local log_streams=$(aws logs describe-log-streams \
        --log-group-name "$log_group_name" \
        --order-by "LastEventTime" \
        --descending \
        --max-items 1 \
        --region "$AWS_REGION" \
        --query 'logStreams[0].logStreamName' \
        --output text 2>/dev/null || echo "")

    if [ -n "$log_streams" ] && [ "$log_streams" != "None" ]; then
        log_success "Recent log activity detected"
    else
        log_warning "No recent log activity found"
    fi

    # Check if dashboard exists
    local dashboard_name="${PROJECT_NAME}-${ENVIRONMENT}"
    if aws cloudwatch get-dashboard \
        --dashboard-name "$dashboard_name" \
        --region "$AWS_REGION" &> /dev/null; then
        log_success "CloudWatch dashboard exists: $dashboard_name"
    else
        log_warning "CloudWatch dashboard not found: $dashboard_name"
    fi
}

verify_security() {
    echo ""
    log_info "=== Verifying Security Configuration ==="

    # Check if WAF is attached to ALB
    local alb_arn=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].LoadBalancerArn' \
        --output text)

    if [ -n "$alb_arn" ]; then
        local waf_association=$(aws wafv2 list-web-acls \
            --scope REGIONAL \
            --region "$AWS_REGION" \
            --query "WebACLs[?contains(Name, '${PROJECT_NAME}-${ENVIRONMENT}')].ARN" \
            --output text 2>/dev/null || echo "")

        if [ -n "$waf_association" ]; then
            log_success "WAF Web ACL is configured"
        else
            log_warning "WAF Web ACL not found or not associated"
        fi
    fi

    # Check SSL/TLS configuration
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text)

    if [ -n "$alb_dns" ]; then
        log_info "Testing SSL configuration..."
        if echo "" | timeout 10 openssl s_client -connect "${alb_dns}:443" 2>/dev/null | grep -q "Verify return code: 0"; then
            log_success "SSL certificate is valid"
        else
            log_warning "SSL certificate validation failed"
        fi
    fi
}

print_verification_summary() {
    local environment=$1

    echo ""
    echo "======================================"
    echo "    DEPLOYMENT VERIFICATION SUMMARY"
    echo "======================================"
    echo "Environment:  $environment"
    echo "Timestamp:    $(date)"
    echo ""
    echo "Verification Results:"
    echo "  Passed:     $CHECKS_PASSED"
    echo "  Warnings:   $CHECKS_WARNINGS"
    echo "  Failed:     $CHECKS_FAILED"
    echo "======================================"

    # Overall status
    if [ $CHECKS_FAILED -eq 0 ]; then
        if [ $CHECKS_WARNINGS -eq 0 ]; then
            log_success "DEPLOYMENT VERIFIED - All checks passed!"
        else
            log_warning "DEPLOYMENT VERIFIED - Passed with $CHECKS_WARNINGS warnings"
        fi
        echo ""
        echo "🚀 Deployment is ready for use!"
        return 0
    else
        log_error "DEPLOYMENT VERIFICATION FAILED - $CHECKS_FAILED critical issues found"
        echo ""
        echo "❌ Deployment needs attention before use!"
        return 1
    fi
}

# Main script
main() {
    local environment=${1:-"staging"}
    ENVIRONMENT=$environment

    echo "======================================"
    echo "    LUDO GAME DEPLOYMENT VERIFICATION"
    echo "======================================"
    echo "Environment: $environment"
    echo "Started:     $(date)"
    echo "======================================"

    # Check prerequisites
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is required but not installed."
        exit 1
    fi

    if ! command -v jq &> /dev/null; then
        log_error "jq is required but not installed."
        exit 1
    fi

    if ! command -v curl &> /dev/null; then
        log_error "curl is required but not installed."
        exit 1
    fi

    # Set environment configuration
    get_environment_config "$environment"

    # Run verification checks
    verify_aws_connectivity
    verify_infrastructure
    verify_service_deployment
    verify_task_health
    verify_load_balancer_health
    verify_application_endpoint
    verify_monitoring
    verify_security

    # Print summary and exit with appropriate code
    if print_verification_summary "$environment"; then
        exit 0
    else
        exit 1
    fi
}

# Handle script arguments
if [ "$#" -eq 0 ]; then
    echo "Usage: $0 [environment]"
    echo "  environment: staging or production"
    echo ""
    echo "Examples:"
    echo "  $0 staging"
    echo "  $0 production"
    echo ""
fi

# Run main function
main "$@"