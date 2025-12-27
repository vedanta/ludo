#!/bin/bash
set -e

# Ludo Game Smoke Test Script
# Usage: ./smoke-test.sh [environment]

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

# Test results
TESTS_PASSED=0
TESTS_FAILED=0
TESTS_WARNINGS=0

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    ((TESTS_PASSED++))
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    ((TESTS_WARNINGS++))
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    ((TESTS_FAILED++))
}

get_environment_config() {
    local env=$1

    case $env in
        "staging")
            ALB_NAME="${PROJECT_NAME}-staging-alb"
            EXPECTED_DOMAIN="staging.ludo-game.com"
            ;;
        "production")
            ALB_NAME="${PROJECT_NAME}-production-alb"
            EXPECTED_DOMAIN="ludo-game.com"
            ;;
        *)
            log_error "Invalid environment: $env. Must be 'staging' or 'production'"
            exit 1
            ;;
    esac
}

get_application_url() {
    log_info "Getting application URL..."

    # Try to get ALB DNS name
    local alb_dns=$(aws elbv2 describe-load-balancers \
        --names "$ALB_NAME" \
        --region "$AWS_REGION" \
        --query 'LoadBalancers[0].DNSName' \
        --output text 2>/dev/null || echo "")

    if [ -n "$alb_dns" ] && [ "$alb_dns" != "None" ]; then
        APP_URL="https://$alb_dns"
        log_info "Using ALB URL: $APP_URL"
    elif [ -n "$EXPECTED_DOMAIN" ]; then
        APP_URL="https://$EXPECTED_DOMAIN"
        log_info "Using custom domain: $APP_URL"
    else
        log_error "Could not determine application URL"
        exit 1
    fi
}

test_health_endpoint() {
    echo ""
    log_info "=== Testing Health Endpoint ==="

    local health_url="${APP_URL}/health"
    log_info "Testing: $health_url"

    if curl -f -s --max-time 10 "$health_url" > /dev/null; then
        log_success "Health endpoint is responding"

        # Check health response content
        local health_response=$(curl -s --max-time 10 "$health_url" 2>/dev/null || echo "")
        if echo "$health_response" | grep -q "healthy\|ok\|status.*ok"; then
            log_success "Health endpoint returns healthy status"
        else
            log_warning "Health endpoint responding but status unclear: $health_response"
        fi
    else
        log_error "Health endpoint is not responding"
    fi
}

test_homepage() {
    echo ""
    log_info "=== Testing Homepage ==="

    log_info "Testing: $APP_URL"

    # Test if homepage loads
    if curl -f -s --max-time 15 "$APP_URL" > /dev/null; then
        log_success "Homepage is accessible"

        # Check if homepage contains expected content
        local homepage_content=$(curl -s --max-time 15 "$APP_URL" 2>/dev/null || echo "")

        if echo "$homepage_content" | grep -qi "ludo"; then
            log_success "Homepage contains expected content (ludo)"
        else
            log_warning "Homepage accessible but may not contain expected content"
        fi

        # Check for HTML structure
        if echo "$homepage_content" | grep -q "<html\|<!DOCTYPE"; then
            log_success "Homepage returns valid HTML"
        else
            log_warning "Homepage may not be returning valid HTML"
        fi
    else
        log_error "Homepage is not accessible"
    fi
}

test_static_assets() {
    echo ""
    log_info "=== Testing Static Assets ==="

    # Test common static asset paths
    local static_paths=(
        "/assets/index.css"
        "/assets/index.js"
        "/assets/ludo-board.svg"
        "/favicon.ico"
        "/manifest.json"
    )

    local assets_tested=0
    local assets_found=0

    for path in "${static_paths[@]}"; do
        local asset_url="${APP_URL}${path}"
        ((assets_tested++))

        if curl -f -s -I --max-time 10 "$asset_url" | grep -q "200\|301\|302"; then
            log_success "Static asset found: $path"
            ((assets_found++))
        else
            log_warning "Static asset not found or not accessible: $path"
        fi
    done

    if [ $assets_found -gt 0 ]; then
        log_info "Found $assets_found/$assets_tested static assets"
    else
        log_warning "No static assets found (may be normal for CDN setup)"
    fi
}

test_api_endpoints() {
    echo ""
    log_info "=== Testing API Endpoints ==="

    # Test common API endpoints (adjust based on actual API)
    local api_endpoints=(
        "/api/health"
        "/api/v1/health"
        "/api/game/status"
    )

    local api_tested=0
    local api_responding=0

    for endpoint in "${api_endpoints[@]}"; do
        local api_url="${APP_URL}${endpoint}"
        ((api_tested++))

        if curl -f -s --max-time 10 "$api_url" > /dev/null; then
            log_success "API endpoint responding: $endpoint"
            ((api_responding++))
        else
            log_warning "API endpoint not responding: $endpoint"
        fi
    done

    if [ $api_responding -eq 0 ]; then
        log_warning "No API endpoints responding (may be frontend-only deployment)"
    else
        log_info "API endpoints responding: $api_responding/$api_tested"
    fi
}

test_performance() {
    echo ""
    log_info "=== Testing Performance ==="

    # Test response time
    log_info "Measuring response time for homepage..."
    local response_time=$(curl -o /dev/null -s -w '%{time_total}' --max-time 30 "$APP_URL" 2>/dev/null || echo "999")

    if (( $(echo "$response_time < 2.0" | bc -l 2>/dev/null || echo "0") )); then
        log_success "Response time is good: ${response_time}s"
    elif (( $(echo "$response_time < 5.0" | bc -l 2>/dev/null || echo "0") )); then
        log_warning "Response time is acceptable: ${response_time}s"
    else
        log_error "Response time is too slow: ${response_time}s"
    fi

    # Test HTTP status
    local http_status=$(curl -o /dev/null -s -w '%{http_code}' --max-time 30 "$APP_URL" 2>/dev/null || echo "000")
    if [ "$http_status" = "200" ]; then
        log_success "HTTP status is 200 OK"
    elif [ "$http_status" = "301" ] || [ "$http_status" = "302" ]; then
        log_warning "HTTP status is redirect: $http_status"
    else
        log_error "HTTP status is not OK: $http_status"
    fi
}

test_security_headers() {
    echo ""
    log_info "=== Testing Security Headers ==="

    local headers_output=$(curl -I -s --max-time 10 "$APP_URL" 2>/dev/null || echo "")

    # Check for important security headers
    if echo "$headers_output" | grep -qi "strict-transport-security"; then
        log_success "HSTS header is present"
    else
        log_warning "HSTS header is missing"
    fi

    if echo "$headers_output" | grep -qi "x-content-type-options"; then
        log_success "X-Content-Type-Options header is present"
    else
        log_warning "X-Content-Type-Options header is missing"
    fi

    if echo "$headers_output" | grep -qi "x-frame-options\|content-security-policy"; then
        log_success "Clickjacking protection headers are present"
    else
        log_warning "Clickjacking protection headers are missing"
    fi
}

test_ssl_certificate() {
    echo ""
    log_info "=== Testing SSL Certificate ==="

    if echo "$APP_URL" | grep -q "https://"; then
        local domain=$(echo "$APP_URL" | sed 's|https://||' | sed 's|/.*||')

        # Test SSL certificate
        if echo "" | timeout 10 openssl s_client -connect "${domain}:443" -servername "$domain" 2>/dev/null | grep -q "Verify return code: 0"; then
            log_success "SSL certificate is valid"
        else
            log_warning "SSL certificate may have issues"
        fi

        # Check certificate expiry (approximate)
        local cert_info=$(echo "" | timeout 10 openssl s_client -connect "${domain}:443" -servername "$domain" 2>/dev/null | openssl x509 -noout -dates 2>/dev/null || echo "")
        if echo "$cert_info" | grep -q "notAfter"; then
            local expiry_date=$(echo "$cert_info" | grep "notAfter" | cut -d'=' -f2)
            log_info "Certificate expires: $expiry_date"
        fi
    else
        log_warning "Not using HTTPS - SSL test skipped"
    fi
}

test_game_functionality() {
    echo ""
    log_info "=== Testing Game Functionality ==="

    # Test if game page loads
    local game_url="${APP_URL}/game"
    if curl -f -s --max-time 10 "$game_url" > /dev/null; then
        log_success "Game page is accessible"
    else
        log_warning "Game page not found (may use different routing)"
    fi

    # Test if JavaScript is loading (check for common game assets)
    local homepage_content=$(curl -s --max-time 15 "$APP_URL" 2>/dev/null || echo "")
    if echo "$homepage_content" | grep -q "script\|js"; then
        log_success "JavaScript appears to be loading"
    else
        log_warning "No JavaScript detected in homepage"
    fi

    # Check for game-specific content
    if echo "$homepage_content" | grep -qi "board\|dice\|player\|game"; then
        log_success "Game-related content detected"
    else
        log_warning "No obvious game content detected"
    fi
}

print_test_summary() {
    local environment=$1

    echo ""
    echo "======================================"
    echo "         SMOKE TEST SUMMARY"
    echo "======================================"
    echo "Environment:  $environment"
    echo "Application:  $APP_URL"
    echo "Timestamp:    $(date)"
    echo ""
    echo "Test Results:"
    echo "  Passed:     $TESTS_PASSED"
    echo "  Warnings:   $TESTS_WARNINGS"
    echo "  Failed:     $TESTS_FAILED"
    echo "======================================"

    # Overall status
    if [ $TESTS_FAILED -eq 0 ]; then
        if [ $TESTS_WARNINGS -eq 0 ]; then
            log_success "All tests passed! Application appears to be healthy."
        else
            log_warning "Tests passed with $TESTS_WARNINGS warnings. Application is functional but may need attention."
        fi
        return 0
    else
        log_error "Some tests failed. Application may not be functioning correctly."
        return 1
    fi
}

# Main script
main() {
    local environment=${1:-"staging"}

    echo "======================================"
    echo "       LUDO GAME SMOKE TESTS"
    echo "======================================"
    echo "Environment: $environment"
    echo "Started:     $(date)"
    echo "======================================"

    # Check prerequisites
    if ! command -v curl &> /dev/null; then
        log_error "curl is required but not installed."
        exit 1
    fi

    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is required but not installed."
        exit 1
    fi

    # Set environment configuration
    get_environment_config "$environment"

    # Get application URL
    get_application_url

    # Run tests
    test_health_endpoint
    test_homepage
    test_static_assets
    test_api_endpoints
    test_performance
    test_security_headers
    test_ssl_certificate
    test_game_functionality

    # Print summary and exit with appropriate code
    if print_test_summary "$environment"; then
        exit 0
    else
        exit 1
    fi
}

# Handle script arguments
if [ "$#" -eq 0 ]; then
    echo "Usage: $0 [environment]"
    echo "  environment: staging or production (default: staging)"
    echo ""
    echo "Examples:"
    echo "  $0 staging"
    echo "  $0 production"
    echo ""
fi

# Run main function
main "$@"