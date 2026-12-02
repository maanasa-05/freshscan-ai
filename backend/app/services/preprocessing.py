import numpy as np
from PIL import Image

def preprocess_image(image: Image.Image, target_size: tuple = (224, 224)) -> np.ndarray:
    """
    Preprocess image for EfficientNetV2B0.
    - Convert to RGB
    - Resize to target size
    - Convert to array
    - Keep values in [0, 255] range as the model handles rescaling internally.
    """
    if image.mode != "RGB":
        image = image.convert("RGB")
        
    image = image.resize(target_size)
    img_array = np.array(image)
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array
