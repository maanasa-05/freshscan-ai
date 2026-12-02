"""
End-to-end integration test for FreshScan AI.

Tests the full round-trip from HTTP request to inference response,
using the running backend in MOCK mode (no real model files needed).

Usage:
    pytest tests/test_e2e.py -v
"""
import io
import os
import sys
import pytest
import httpx
from PIL import Image

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_URL = os.environ.get("FRESHSCAN_API_URL", "http://localhost:8000")
TIMEOUT = 30  # seconds


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_jpeg(width: int = 300, height: int = 300, color=(80, 160, 80)) -> bytes:
    """Generate a minimal in-memory JPEG for upload testing."""
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def api(path: str) -> str:
    return f"{BASE_URL}{path}"


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestHealthEndpoint:
    def test_health_ok(self):
        resp = httpx.get(api("/health"), timeout=TIMEOUT)
        assert resp.status_code == 200
        data = resp.json()
        assert data.get("status") == "ok"

    def test_health_contains_version(self):
        resp = httpx.get(api("/health"), timeout=TIMEOUT)
        assert resp.status_code == 200
        data = resp.json()
        assert "version" in data or "uptime" in data or "model_loaded" in data


class TestClassesEndpoint:
    def test_classes_returns_list(self):
        resp = httpx.get(api("/classes"), timeout=TIMEOUT)
        assert resp.status_code == 200
        data = resp.json()
        assert "classes" in data
        classes = data["classes"]
        assert isinstance(classes, list)
        assert len(classes) >= 10  # at least our 12 supported classes

    def test_classes_includes_banana(self):
        resp = httpx.get(api("/classes"), timeout=TIMEOUT)
        data = resp.json()
        assert "banana" in data["classes"]


class TestPredictEndpoint:
    def test_predict_jpeg_returns_200(self):
        jpeg_bytes = make_jpeg()
        resp = httpx.post(
            api("/api/v1/predict"),
            files={"file": ("fruit.jpg", jpeg_bytes, "image/jpeg")},
            timeout=TIMEOUT,
        )
        assert resp.status_code == 200

    def test_predict_response_schema(self):
        jpeg_bytes = make_jpeg()
        resp = httpx.post(
            api("/api/v1/predict"),
            files={"file": ("fruit.jpg", jpeg_bytes, "image/jpeg")},
            timeout=TIMEOUT,
        )
        assert resp.status_code == 200
        data = resp.json()
        # Must have at least one of: predicted_class or error code
        assert "predicted_class" in data or "error_code" in data

    def test_predict_rejects_text_file(self):
        fake = io.BytesIO(b"not an image file at all")
        resp = httpx.post(
            api("/api/v1/predict"),
            files={"file": ("note.txt", fake, "text/plain")},
            timeout=TIMEOUT,
        )
        assert resp.status_code in (400, 415, 422)

    def test_predict_rejects_oversized_file(self):
        # 11 MB of zeros pretending to be a JPEG
        big = io.BytesIO(b"\xff\xd8" + b"\x00" * (11 * 1024 * 1024))
        resp = httpx.post(
            api("/api/v1/predict"),
            files={"file": ("big.jpg", big, "image/jpeg")},
            timeout=TIMEOUT,
        )
        assert resp.status_code in (400, 413, 422)

    def test_predict_tiny_image_flagged(self):
        # 10x10 image — should be rejected (below minimum dimension)
        tiny = make_jpeg(width=10, height=10)
        resp = httpx.post(
            api("/api/v1/predict"),
            files={"file": ("tiny.jpg", tiny, "image/jpeg")},
            timeout=TIMEOUT,
        )
        # Backend should reject or flag as low quality
        assert resp.status_code in (200, 400, 422)
        if resp.status_code == 200:
            data = resp.json()
            # If it passes, confidence should be low or it should be flagged
            if "confidence" in data:
                assert data.get("error_code") is not None or data.get("confidence", 1.0) < 0.9


class TestModelsInfoEndpoint:
    def test_models_info_ok(self):
        resp = httpx.get(api("/models/info"), timeout=TIMEOUT)
        assert resp.status_code == 200
        data = resp.json()
        assert "classifier" in data

    def test_ripeness_models_listed(self):
        resp = httpx.get(api("/models/info"), timeout=TIMEOUT)
        data = resp.json()
        assert "ripeness_models" in data
        assert isinstance(data["ripeness_models"], (dict, list))
