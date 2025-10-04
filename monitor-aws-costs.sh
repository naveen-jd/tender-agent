#!/bin/bash
# AWS Cost Monitoring Script for Tender Researcher Agent

echo "💰 AWS Cost Monitor - Tender Researcher Agent"
echo "=============================================="

# Set your stack name
STACK_NAME="tender-researcher-agent"

# Get current month costs
CURRENT_MONTH=$(date +%Y-%m)
START_DATE="${CURRENT_MONTH}-01"
END_DATE=$(date +%Y-%m-%d)

echo "Monitoring period: ${START_DATE} to ${END_DATE}"
echo ""

# Function to get service costs
get_service_cost() {
    local service=$1
    local cost=$(aws ce get-cost-and-usage \
        --time-period Start=${START_DATE},End=${END_DATE} \
        --granularity MONTHLY \
        --metrics "BlendedCost" \
        --group-by Type=DIMENSION,Key=SERVICE \
        --filter "{\"Dimensions\":{\"Key\":\"SERVICE\",\"Values\":[\"${service}\"]}}" \
        --query 'ResultsByTime[0].Groups[?Keys[0]==`'${service}'`].Metrics.BlendedCost.Amount' \
        --output text 2>/dev/null || echo "0")

    echo $cost
}

# Lambda costs
LAMBDA_COST=$(get_service_cost "AWS Lambda")
echo "🔹 Lambda:        $LAMBDA_COST USD"

# API Gateway costs
APIGW_COST=$(get_service_cost "Amazon API Gateway")
echo "🔹 API Gateway:   $APIGW_COST USD"

# DynamoDB costs
DYNAMODB_COST=$(get_service_cost "Amazon DynamoDB")
echo "🔹 DynamoDB:      $DYNAMODB_COST USD"

# S3 costs
S3_COST=$(get_service_cost "Amazon Simple Storage Service")
echo "🔹 S3:            $S3_COST USD"

# CloudFront costs
CLOUDFRONT_COST=$(get_service_cost "Amazon CloudFront")
echo "🔹 CloudFront:    $CLOUDFRONT_COST USD"

# ECR costs (container registry)
ECR_COST=$(get_service_cost "Amazon Elastic Container Registry")
echo "🔹 ECR:           $ECR_COST USD"

# Calculate total
TOTAL_COST=$(echo "$LAMBDA_COST + $APIGW_COST + $DYNAMODB_COST + $S3_COST + $CLOUDFRONT_COST + $ECR_COST" | bc -l 2>/dev/null || echo "0")

echo ""
echo "💵 Total Cost:    $TOTAL_COST USD"
echo ""

# Usage metrics
echo "📊 Usage Metrics (Last 24 hours)"
echo "----------------------------------"

# Lambda invocations
INVOCATIONS=$(aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Invocations \
    --start-time $(date -d '24 hours ago' -u +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 86400 \
    --statistics Sum \
    --dimensions Name=FunctionName,Value=tender-researcher-prod \
    --query 'Datapoints[0].Sum' \
    --output text 2>/dev/null || echo "0")

echo "🔹 Lambda Invocations: $INVOCATIONS"

# Average duration
DURATION=$(aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Duration \
    --start-time $(date -d '24 hours ago' -u +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 86400 \
    --statistics Average \
    --dimensions Name=FunctionName,Value=tender-researcher-prod \
    --query 'Datapoints[0].Average' \
    --output text 2>/dev/null || echo "0")

echo "🔹 Avg Duration: $(printf "%.1f" $DURATION) seconds"

# DynamoDB reads/writes
READS=$(aws cloudwatch get-metric-statistics \
    --namespace AWS/DynamoDB \
    --metric-name ConsumedReadCapacityUnits \
    --start-time $(date -d '24 hours ago' -u +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 86400 \
    --statistics Sum \
    --dimensions Name=TableName,Value=tender-researcher-cache-prod \
    --query 'Datapoints[0].Sum' \
    --output text 2>/dev/null || echo "0")

echo "🔹 DynamoDB Reads: $READS"

echo ""
echo "🎯 Cost Optimization Tips:"
echo "• Lambda: Keep under 1M invocations/month for free tier"
echo "• DynamoDB: Monitor read/write capacity usage"
echo "• S3: Use CloudFront to reduce direct S3 costs"
echo "• Set up billing alerts in AWS Budgets"

echo ""
echo "💡 To set up billing alerts:"
echo "1. Go to AWS Budgets in the console"
echo "2. Create a cost budget for $50/month"
echo "3. Configure email alerts"

