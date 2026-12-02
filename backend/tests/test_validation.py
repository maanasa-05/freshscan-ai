import pytest
import io
from fastapi import UploadFile
from app.services.image_validation import validate_image

@pytest.mark.anyio
async def test_validate_image_oversize():
    class MockFile:
        content_type = "image/jpeg"
        async def read(self):
            return b"0" * (10 * 1024 * 1024 + 1)
            
    with pytest.raises(ValueError, match="FILE_TOO_LARGE"):
        await validate_image(MockFile())
