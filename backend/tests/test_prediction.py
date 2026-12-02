import io
from PIL import Image

def test_predict_invalid_image(client):
    response = client.post("/predict", files={"file": ("test.txt", b"not an image", "text/plain")})
    assert response.status_code == 400
    assert response.json()["error_code"] == "UNSUPPORTED_FORMAT"

def test_predict_valid_image(client):
    # Create dummy image
    img = Image.new('RGB', (100, 100))
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    
    response = client.post("/predict", files={"file": ("test.jpg", img_byte_arr.read(), "image/jpeg")})
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "classification" in data
    assert "ripeness" in data
