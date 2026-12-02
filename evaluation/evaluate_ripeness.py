import os
import argparse
import json
import numpy as np
import tensorflow as tf
from pathlib import Path

def evaluate_ripeness(fruit, model_dir, data_dir, results_base_dir):
    results_dir = Path(results_base_dir) / fruit
    results_dir.mkdir(parents=True, exist_ok=True)
    
    test_dir = os.path.join(data_dir, fruit, 'test')
    if not os.path.exists(test_dir):
        print(f"Skipping evaluation. Test directory not found: {test_dir}")
        return
        
    test_ds = tf.keras.utils.image_dataset_from_directory(
        test_dir, image_size=(224, 224), batch_size=16, label_mode='categorical', shuffle=False
    )
    
    model_path = os.path.join(model_dir, f"{fruit}.keras")
    if not os.path.exists(model_path):
        print(f"Model not found: {model_path}")
        return
        
    model = tf.keras.models.load_model(model_path)
    
    predictions = model.predict(test_ds)
    y_pred = np.argmax(predictions, axis=1)
    
    y_true = []
    for _, labels in test_ds:
        y_true.extend(np.argmax(labels.numpy(), axis=1))
    y_true = np.array(y_true)
    
    acc = np.mean(y_pred == y_true)
    
    results = {
        "fruit": fruit,
        "accuracy": float(acc)
    }
    
    with open(results_dir / 'metrics.json', 'w') as f:
        json.dump(results, f, indent=4)
        
    print(f"Evaluation complete for {fruit}. Accuracy: {acc:.4f}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fruit", type=str, required=True, choices=["banana", "mango", "tomato"])
    parser.add_argument("--model_dir", type=str, default="models/ripeness")
    parser.add_argument("--data_dir", type=str, default="data/processed/ripeness")
    parser.add_argument("--results_base_dir", type=str, default="results/ripeness")
    args = parser.parse_args()
    
    evaluate_ripeness(args.fruit, args.model_dir, args.data_dir, args.results_base_dir)
