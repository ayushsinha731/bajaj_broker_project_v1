import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def auth_token():
    # Login to get token
    response = client.post(
        "/token",
        data={"username": "testuser", "password": "password"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture
def auth_header(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}

def test_login():
    response = client.post(
        "/token",
        data={"username": "testuser", "password": "password"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_get_instruments(auth_header):
    response = client.get("/api/v1/instruments/", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert data[0]["symbol"] == "RELIANCE"

def test_place_market_order_buy(auth_header):
    # Market Order BUY (should execute immediately)
    order_payload = {
        "symbol": "TCS",
        "quantity": 10,
        "orderType": "BUY",
        "orderStyle": "MARKET"
    }
    response = client.post("/api/v1/orders/", json=order_payload, headers=auth_header)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "EXECUTED"
    assert data["symbol"] == "TCS"
    return data["orderId"]

def test_place_limit_order_pending(auth_header):
    # Limit Order BUY with low price (should be PLACED)
    order_payload = {
        "symbol": "TCS",
        "quantity": 5,
        "price": 100.0, # Way below LTP
        "orderType": "BUY",
        "orderStyle": "LIMIT"
    }
    response = client.post("/api/v1/orders/", json=order_payload, headers=auth_header)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "PLACED"
    return data["orderId"]

def test_get_order_status(auth_header):
    # Place an order first
    order_id = test_place_market_order_buy(auth_header)
    
    response = client.get(f"/api/v1/orders/{order_id}", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["orderId"] == order_id

def test_get_trades(auth_header):
    # Ensure a trade exists
    test_place_market_order_buy(auth_header)
    
    response = client.get("/api/v1/trades/", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

def test_get_portfolio(auth_header):
    # Ensure portfolio has items
    test_place_market_order_buy(auth_header)
    
    response = client.get("/api/v1/portfolio/", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "currentValue" in data[0]

def test_invalid_order_quantity(auth_header):
    order_payload = {
        "symbol": "TCS",
        "quantity": 0, # Invalid
        "orderType": "BUY",
        "orderStyle": "MARKET"
    }
    response = client.post("/api/v1/orders/", json=order_payload, headers=auth_header)
    assert response.status_code == 422 # Validation Error

