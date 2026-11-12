# cicd-lab: CI/CD on AWS for a React + Python Lambda app

A GitHub push runs CodePipeline: CodeBuild tests and packages once, CloudFormation (SAM) deploys to `dev`,
a person approves, then the same artifact deploys to `prod` with a CodeDeploy canary on the Lambda alias
(pre-traffic hook + error alarm). The React site is served from private S3 behind CloudFront.

Use a personal sandbox AWS account. Full explanation, exercises and interview prep are in the companion
document "Hands-on Lab: CI/CD on AWS for a React + Python Lambda App".

## Layout

```
backend/src/handlers/   orders.py (API), pre_traffic.py (CodeDeploy smoke-test hook)
backend/tests/          pytest tests
frontend/               React + Vite app (reads /config.json at runtime)
scripts/                publish_frontend.sh (per-environment frontend release)
template.yaml           app stack: Lambda, API Gateway, S3, CloudFront, alarm, canary
buildspec.yml           CodeBuild: lint, tests, audit, package
pipeline.yaml           the pipeline, CodeBuild projects and IAM roles
```

## Prerequisites

AWS CLI v2 (configured), Git, Python 3.12, Node.js 20, an empty GitHub repo named `cicd-lab`.
Optional: AWS SAM CLI and Docker for `sam local start-api`.

## Steps

1. Generate the lock file (the pipeline uses `npm ci`, which requires it) and test locally:

   ```bash
   cd frontend && npm install && npm test && cd ..
   python -m venv .venv && source .venv/bin/activate
   pip install -r backend/requirements-dev.txt
   PYTHONPATH=backend/src pytest backend/tests
   ```

2. Push to GitHub (commit `frontend/package-lock.json`):

   ```bash
   chmod +x scripts/publish_frontend.sh
   git init && git add . && git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/<your-username>/cicd-lab.git
   git push -u origin main
   ```

3. Create the pipeline (the only manual deploy):

   ```bash
   aws cloudformation deploy --template-file pipeline.yaml --stack-name orders-app-pipeline \
     --capabilities CAPABILITY_IAM --parameter-overrides GitHubOwner=<your-username> GitHubRepo=cicd-lab
   ```

4. Authorize the GitHub connection once: console > Developer Tools > Settings > Connections >
   `orders-app-github` > Update pending connection. Then open CodePipeline > `orders-app-pipeline` > Release change.
   (The first run fails at Source until you do this.)

5. Approve at the ApproveProd stage after checking the dev site. Stack outputs give the site URLs:

   ```bash
   aws cloudformation describe-stacks --stack-name orders-app-dev --query "Stacks[0].Outputs" --output table
   ```

6. See the canary: the first deploy only creates stacks. Change `orders.py`, push, approve, and watch CodeDeploy shift traffic.

## Cleanup (order matters)

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3 rm "s3://orders-app-dev-frontend-${ACCOUNT}" --recursive
aws s3 rm "s3://orders-app-prod-frontend-${ACCOUNT}" --recursive
aws cloudformation delete-stack --stack-name orders-app-dev
aws cloudformation delete-stack --stack-name orders-app-prod
aws cloudformation wait stack-delete-complete --stack-name orders-app-dev
aws cloudformation wait stack-delete-complete --stack-name orders-app-prod
ARTIFACTS=$(aws cloudformation describe-stacks --stack-name orders-app-pipeline \
  --query "Stacks[0].Outputs[?OutputKey=='ArtifactBucketName'].OutputValue" --output text)
aws s3 rm "s3://${ARTIFACTS}" --recursive
aws cloudformation delete-stack --stack-name orders-app-pipeline
```

## Known first-run adjustments

Not yet run in a live AWS account. Likely tweaks: the CodeBuild `runtime-versions` for your image, an extra IAM
action on `CloudFormationRole` (read the failed stack event), and the GitHub connection authorization.
