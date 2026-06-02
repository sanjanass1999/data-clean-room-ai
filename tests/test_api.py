from fastapi.testclient import TestClient
from main import app

# Create a mock web browser to test our API
client = TestClient(app)

def test_health_check():
    """Test 1: Is the server awake?"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "status": "success", 
        "message": "AI-Powered FastAPI is running perfectly!"
    }

def test_security_door_locked():
    """Test 2: Is the Text-to-SQL route properly locked?"""
    # Try to ask a question WITHOUT a VIP pass
    response = client.post("/analytics/ask", json={
        "question": "How many users are there?"
    })
    
    # We EXPECT a 403 Forbidden because we don't have a token!
    assert response.status_code == 401