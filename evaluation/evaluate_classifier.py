import os
import argparse
import json
import numpy as np
import tensorflow as tf
from pathlib import Path

def evaluate_classifier(model_path, data_dir, results_dir):
    Path(results_dir).mkdir(parents=True, exist_ok=True)
    test_dir = os.path.join(data_dir, 'test')
    
    if not os.path.exists(test_dir):
        print(f"Skipping evaluation. Test directory not found: {test_dir}")
        return
        
    test_ds = tf.keras.utils.image_dataset_from_directory(
        test_dir, image_size=(224, 224), batch_size=32, label_mode='categorical', shuffle=False
    )
    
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
    
    # Calculate top-3 accuracy
    top3_preds = np.argsort(predictions, axis=1)[:, -3:]
    top3_acc = np.mean([y_true[i] in top3_preds[i] for i in range(len(y_true))])
    
    results = {
        "accuracy": float(acc),
        "top_3_accuracy": float(top3_acc)
    }
    
    with open(os.path.join(results_dir, 'metrics.json'), 'w') as f:
        json.dump(results, f, indent=4)
        
    print(f"Evaluation complete. Accuracy: {acc:.4f}, Top-3: {top3_acc:.4f}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, default="models/classification/classifier.keras")
    parser.add_argument("--data_dir", type=str, default="data/processed/classification")
    parser.add_argument("--results_dir", type=str, default="results/classification")
    args = parser.parse_args()
    
    evaluate_classifier(args.model_path, args.data_dir, args.results_dir)
