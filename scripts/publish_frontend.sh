#!/usr/bin/env bash
set -euo pipefail

: "${STACK_NAME:?STACK_NAME environment variable is required}"

output() {
  aws cloudformation describe-stacks --stack-name "$STACK_NAME" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text
}

BUCKET="$(output FrontendBucketName)"
DISTRIBUTION_ID="$(output DistributionId)"
API_URL="$(output ApiUrl)"
SITE_URL="$(output SiteUrl)"

echo "Stack: $STACK_NAME  Bucket: $BUCKET  API: $API_URL"

# 1. Runtime config for this environment (the build itself is identical everywhere)
printf '{"apiUrl": "%s"}\n' "$API_URL" > frontend/dist/config.json

# 2. Hashed asset files first: safe to cache for a year
aws s3 sync frontend/dist/ "s3://${BUCKET}/" --delete \
  --exclude "index.html" --exclude "config.json" \
  --cache-control "public,max-age=31536000,immutable"

# 3. Then the entry point and config: browsers must always revalidate
aws s3 cp frontend/dist/index.html "s3://${BUCKET}/index.html" \
  --cache-control "no-cache" --content-type "text/html"
aws s3 cp frontend/dist/config.json "s3://${BUCKET}/config.json" \
  --cache-control "no-cache" --content-type "application/json"

# 4. Tell CloudFront to drop its cached copies of those two files
aws cloudfront create-invalidation --distribution-id "$DISTRIBUTION_ID" \
  --paths "/index.html" "/config.json" > /dev/null

# 5. Smoke test the API this site points at
curl --fail --silent --show-error "${API_URL}/orders" > /dev/null
echo "Published. Site: $SITE_URL"
