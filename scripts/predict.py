import os
import argparse
import json
import numpy as np
import tensorflow as tf
from pathlib import Path
from PIL import Image

def load_image(image_path, target_size=(224, 224)):
    img = Image.open(image_path).convert('RGB')
    img = img.resize(target_size)
    img_array = np.array(img)
    return np.expand_dims(img_array, axis=0) # [1, 224, 224, 3]

def predict(image_path, classification_model="models/classification/classifier.keras", ripeness_model_dir="models/ripeness", threshold=0.5):
    if not os.path.exists(image_path):
        print(f"Error: Image {image_path} not found.")
        return
        
    if not os.path.exists(classification_model):
        print(f"Error: Classifier model not found at {classification_model}")
        return
        
    img_array = load_image(image_path)
    
    # Classification
    classifier = tf.keras.models.load_model(classification_model)
    preds = classifier.predict(img_array)[0]
    
    max_idx = np.argmax(preds)
    confidence = preds[max_idx]
    
    metadata_path = os.path.join(os.path.dirname(classification_model), "metadata.json")
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            classes = json.load(f).get("classes", [])
    else:
        # Fallback to standard classes if metadata is missing
        classes = ["apple", "banana", "carrot", "cucumber", "lemon", "mango", 
                   "orange", "papaya", "potato", "strawberry", "tomato", "watermelon"]
                   
    if max_idx < len(classes):
        pred_class = classes[max_idx]
    else:
        pred_class = f"class_{max_idx}"
        
    if confidence < threshold:
        print(f"Prediction: Unknown (Confidence {confidence:.2f} < Threshold {threshold})")
        return
        
    print(f"Classification: {pred_class} (Confidence: {confidence:.2f})")
    
    # Ripeness Analysis
    ripeness_model_path = os.path.join(ripeness_model_dir, f"{pred_class}.keras")
    if os.path.exists(ripeness_model_path):
        ripeness_model = tf.keras.models.load_model(ripeness_model_path)
        r_preds = ripeness_model.predict(img_array)[0]
        r_idx = np.argmax(r_preds)
        
        r_metadata_path = os.path.join(ripeness_model_dir, f"{pred_class}_metadata.json")
        if os.path.exists(r_metadata_path):
            with open(r_metadata_path, 'r') as f:
                r_classes = json.load(f).get("classes", [])
            r_pred_class = r_classes[r_idx]
        else:
            r_pred_class = f"stage_{r_idx}"
            
        print(f"Ripeness Stage: {r_pred_class} (Confidence: {r_preds[r_idx]:.2f})")
    elif pred_class in ["banana", "mango", "tomato"]:
        print(f"Notice: Ripeness model for {pred_class} not found at {ripeness_model_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run FreshScan AI Prediction")
    parser.add_argument("--image", type=str, required=True, help="Path to input image")
    parser.add_argument("--classifier", type=str, default="models/classification/classifier.keras", help="Path to classification model")
    parser.add_argument("--ripeness_dir", type=str, default="models/ripeness", help="Directory containing ripeness models")
    parser.add_argument("--threshold", type=float, default=0.5, help="Confidence threshold")
    
    args = parser.parse_args()
    predict(args.image, args.classifier, args.ripeness_dir, args.threshold)
