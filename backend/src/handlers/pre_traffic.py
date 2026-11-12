import json
import os

import boto3

codedeploy = boto3.client("codedeploy")
lambda_client = boto3.client("lambda")


def handler(event, context):
    deployment_id = event["DeploymentId"]
    execution_id = event["LifecycleEventHookExecutionId"]
    status = "Failed"

    try:
        response = lambda_client.invoke(
            FunctionName=os.environ["NEW_VERSION"],
            InvocationType="RequestResponse",
            Payload=json.dumps({"httpMethod": "GET", "path": "/orders"}).encode(),
        )
        result = json.loads(response["Payload"].read())
        body = json.loads(result.get("body", "{}"))
        if result.get("statusCode") == 200 and len(body.get("orders", [])) > 0:
            status = "Succeeded"
    except Exception as exc:  # any failure means do not shift traffic
        print(f"Smoke test failed: {exc}")

    codedeploy.put_lifecycle_event_hook_execution_status(
        deploymentId=deployment_id,
        lifecycleEventHookExecutionId=execution_id,
        status=status,
    )
    return status
