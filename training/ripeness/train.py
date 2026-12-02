import os
import argparse
import json
import tensorflow as tf
from pathlib import Path
from training.common.utils import set_seed, get_callbacks, load_config, log_experiment
from training.classification.build_model import build_classifier

def train_ripeness(fruit, data_dir, output_dir):
    set_seed(42)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    config_path = "config/ripeness_models.yaml"
    if os.path.exists(config_path):
        config = load_config(config_path)
        fruit_config = config.get(fruit, {})
    else:
        fruit_config = {}
        
    fruit_data_dir = os.path.join(data_dir, fruit)
    train_dir = os.path.join(fruit_data_dir, 'train')
    val_dir = os.path.join(fruit_data_dir, 'val')
    
    if not os.path.exists(train_dir):
        print(f"Skipping training. Data directory not found: {train_dir}")
        return
        
    train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir, image_size=(224, 224), batch_size=16, label_mode='categorical'
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir, image_size=(224, 224), batch_size=16, label_mode='categorical'
    )
    
    num_classes = len(train_ds.class_names)
    # Using generic build_classifier (same architecture)
    model, backbone = build_classifier(num_classes=num_classes)
    
    model_path = output_path / f"{fruit}.keras"
    
    # Phase 1: Train top layers
    model.compile(
        optimizer=tf.keras.optimizers.AdamW(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )
    model.fit(
        train_ds, validation_data=val_ds, epochs=5,
        callbacks=get_callbacks(str(model_path))
    )
    
    # Phase 2: Fine-tuning
    backbone.trainable = True
    model.compile(
        optimizer=tf.keras.optimizers.AdamW(learning_rate=1e-5),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )
    model.fit(
        train_ds, validation_data=val_ds, epochs=10,
        callbacks=get_callbacks(str(model_path))
    )
    
    metadata = {
        "fruit": fruit,
        "classes": train_ds.class_names,
        "input_shape": [224, 224, 3]
    }
    with open(output_path / f'{fruit}_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=4)
        
    log_experiment("results/experiments", {
        "model": f"ripeness_{fruit}",
        "classes": train_ds.class_names
    })

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fruit", type=str, required=True, choices=["banana", "mango", "tomato"])
    parser.add_argument("--data_dir", type=str, default="data/processed/ripeness")
    parser.add_argument("--output_dir", type=str, default="models/ripeness")
    args = parser.parse_args()
    
    train_ripeness(args.fruit, args.data_dir, args.output_dir)
