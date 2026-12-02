import os
import argparse
import json
import numpy as np
import tensorflow as tf
from pathlib import Path

def calibrate_threshold(model_path, data_dir, results_dir):
    Path(results_dir).mkdir(parents=True, exist_ok=True)
    val_dir = os.path.join(data_dir, 'val')
    
    if not os.path.exists(val_dir) or not os.path.exists(model_path):
        print("Model or validation data not found.")
        return
        
    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir, image_size=(224, 224), batch_size=32, label_mode='categorical', shuffle=False
    )
    
    model = tf.keras.models.load_model(model_path)
    predictions = model.predict(val_ds)
    confidences = np.max(predictions, axis=1)
    
    # Calculate ECE (Expected Calibration Error) over bins
    bins = np.linspace(0, 1, 11)
    
    y_true = []
    for _, labels in val_ds:
        y_true.extend(np.argmax(labels.numpy(), axis=1))
    y_true = np.array(y_true)
    y_pred = np.argmax(predictions, axis=1)
    corrects = (y_pred == y_true)
    
    ece = 0.0
    for i in range(len(bins)-1):
        bin_lower = bins[i]
        bin_upper = bins[i+1]
        in_bin = (confidences > bin_lower) & (confidences <= bin_upper)
        prop_in_bin = np.mean(in_bin)
        if prop_in_bin > 0:
            accuracy_in_bin = np.mean(corrects[in_bin])
            avg_confidence_in_bin = np.mean(confidences[in_bin])
            ece += np.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin
            
    # Simple threshold selection
    threshold = np.percentile(confidences, 5) # 95% of val data is above this
    
    results = {
        "ECE": float(ece),
        "suggested_threshold": float(threshold)
    }
    
    with open(os.path.join(results_dir, 'calibration.json'), 'w') as f:
        json.dump(results, f, indent=4)
        
    print(f"Calibration complete. ECE: {ece:.4f}, Suggested Threshold: {threshold:.4f}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, default="models/classification/classifier.keras")
    parser.add_argument("--data_dir", type=str, default="data/processed/classification")
    parser.add_argument("--results_dir", type=str, default="results/calibration")
    args = parser.parse_args()
    
    calibrate_threshold(args.model_path, args.data_dir, args.results_dir)
