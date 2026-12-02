from fastapi import UploadFile, HTTPException
from PIL import Image
import io

MAX_FILE_SIZE = 10 * 1024 * 1024 # 10 MB
ALLOWED_FORMATS = {'JPEG', 'JPG', 'PNG', 'WEBP'}
ALLOWED_MIMES = {'image/jpeg', 'image/png', 'image/webp'}

async def validate_image(file: UploadFile) -> Image.Image:
    if file.content_type not in ALLOWED_MIMES:
        raise ValueError(f"UNSUPPORTED_FORMAT: {file.content_type}")
    
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise ValueError("FILE_TOO_LARGE: Image exceeds 10MB limit")
        
    try:
        image = Image.open(io.BytesIO(contents))
        image.verify()  # verify format
        image = Image.open(io.BytesIO(contents)) # reopen after verify
        
        # Check actual format
        if image.format.upper() not in ALLOWED_FORMATS:
            raise ValueError(f"UNSUPPORTED_FORMAT: {image.format}")
            
        return image
    except Exception as e:
        if isinstance(e, ValueError) and str(e).startswith("UNSUPPORTED_FORMAT") or str(e).startswith("FILE_TOO_LARGE"):
            raise
        raise ValueError("INVALID_IMAGE: Could not decode image")
