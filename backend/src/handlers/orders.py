import json
import os

ORDERS = [
    {"order_id": 1, "customer": "Acme Corp", "total": 120.50, "status": "PAID"},
    {"order_id": 2, "customer": "Globex", "total": 75.00, "status": "PENDING"},
    {"order_id": 3, "customer": "Initech", "total": 310.25, "status": "SHIPPED"},
]


def handler(event, context):
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps({"stage": os.environ.get("STAGE", "local"), "orders": ORDERS}),
    }
