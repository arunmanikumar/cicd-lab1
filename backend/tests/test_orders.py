import json

from handlers.orders import handler


def test_orders_returns_200_and_orders():
    response = handler({}, None)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["orders"]) > 0


def test_orders_have_required_fields():
    body = json.loads(handler({}, None)["body"])
    for order in body["orders"]:
        assert {"order_id", "customer", "total", "status"} <= order.keys()
