import os
import random
import numpy as np
import tensorflow as tf
import yaml
import json
from pathlib import Path
from tensorflow.keras import layers

def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)

def load_config(config_path):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def get_augmentation_layer(is_ripeness=False):
    aug_layers = [
        layers.RandomFlip("horizontal_and_vertical"),
        layers.RandomRotation(0.0416), # ~15 degrees
        layers.RandomZoom(height_factor=(-0.1, -0.2)),
        layers.RandomTranslation(height_factor=0.1, width_factor=0.1),
        layers.RandomBrightness(factor=0.2),
        layers.RandomContrast(factor=0.2),
    ]
    if not is_ripeness:
        # Avoid extreme color shifts for ripeness
        pass
        
    return tf.keras.Sequential(aug_layers, name="data_augmentation")

def get_callbacks(model_path, patience=5):
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=model_path,
            save_best_only=True,
            monitor="val_loss"
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=patience,
            restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.2,
            patience=3,
            min_lr=1e-6
        )
    ]
    return callbacks

def log_experiment(experiment_dir, data):
    Path(experiment_dir).mkdir(parents=True, exist_ok=True)
    exp_files = list(Path(experiment_dir).glob("experiment_*.json"))
    exp_id = len(exp_files) + 1
    file_path = Path(experiment_dir) / f"experiment_{exp_id:03d}.json"
    
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)
