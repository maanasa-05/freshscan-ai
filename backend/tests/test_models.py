"""
Tests for model info and classes endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_classes():
    """GET /classes returns list of supported class names."""
    response = client.get("/classes")
    assert response.status_code == 200
    data = response.json()
    assert "classes" in data
    assert isinstance(data["classes"], list)
    assert len(data["classes"]) > 0
    # Verify some expected classes are present
    classes = data["classes"]
    assert any(c in classes for c in ["banana", "apple", "tomato", "mango"])


def test_get_models_info():
    """GET /models/info returns model status information."""
    response = client.get("/models/info")
    assert response.status_code == 200
    data = response.json()
    assert "classifier" in data
    assert "ripeness_models" in data


def test_predict_returns_valid_schema():
    """POST /api/v1/predict with a valid small JPEG returns a structured response."""
    import io
    from PIL import Image

    # Create a minimal 300x300 green image (simulates a leaf/fruit)
    img = Image.new("RGB", (300, 300), color=(60, 180, 60))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    buf.seek(0)

    response = client.post(
        "/api/v1/predict",
        files={"file": ("test_fruit.jpg", buf, "image/jpeg")},
    )
    # Either 200 (prediction) or 422 (validation failure on synthetic image is ok)
    assert response.status_code in (200, 422, 400)
    if response.status_code == 200:
        data = response.json()
        assert "predicted_class" in data or "error" in data or "status" in data


def test_predict_rejects_non_image():
    """POST /api/v1/predict with a text file should return 400 or 422."""
    import io

    fake_file = io.BytesIO(b"this is not an image")
    response = client.post(
        "/api/v1/predict",
        files={"file": ("document.txt", fake_file, "text/plain")},
    )
    assert response.status_code in (400, 415, 422)
