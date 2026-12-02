import os
import argparse
import json
import numpy as np
import tensorflow as tf
from pathlib import Path

def evaluate_unknowns(model_path, unknown_data_dir, results_dir, threshold=0.6):
    Path(results_dir).mkdir(parents=True, exist_ok=True)
    
    if not os.path.exists(unknown_data_dir) or not os.path.exists(model_path):
        print("Model or unknown data not found.")
        return
        
    unknown_ds = tf.keras.utils.image_dataset_from_directory(
        unknown_data_dir, image_size=(224, 224), batch_size=32, label_mode=None, shuffle=False
    )
    
    model = tf.keras.models.load_model(model_path)
    predictions = model.predict(unknown_ds)
    confidences = np.max(predictions, axis=1)
    
    false_acceptance = np.mean(confidences >= threshold)
    
    results = {
        "threshold": threshold,
        "false_acceptance_rate": float(false_acceptance),
        "mean_confidence": float(np.mean(confidences))
    }
    
    with open(os.path.join(results_dir, 'ood_metrics.json'), 'w') as f:
        json.dump(results, f, indent=4)
        
    print(f"OOD Evaluation complete. False Acceptance Rate at {threshold}: {false_acceptance:.4f}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, default="models/classification/classifier.keras")
    parser.add_argument("--unknown_data_dir", type=str, default="data/raw/unknown")
    parser.add_argument("--results_dir", type=str, default="results/classification")
    parser.add_argument("--threshold", type=float, default=0.6)
    args = parser.parse_args()
    
    evaluate_unknowns(args.model_path, args.unknown_data_dir, args.results_dir, args.threshold)
