import os
import argparse
import json
import tensorflow as tf
from pathlib import Path
from training.common.utils import set_seed, get_callbacks, log_experiment
from training.classification.build_model import build_classifier

def train(data_dir, output_dir, epochs_phase1=5, epochs_phase2=10):
    set_seed(42)
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    train_dir = os.path.join(data_dir, 'train')
    val_dir = os.path.join(data_dir, 'val')



    
    if not os.path.exists(train_dir):
        print(f"Skipping training. Data directory not found: {train_dir}")
        return


        
    train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir, image_size=(224, 224), batch_size=32, label_mode='categorical'
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir, image_size=(224, 224), batch_size=32, label_mode='categorical'
    )
    
    num_classes = len(train_ds.class_names)
    model, backbone = build_classifier(num_classes=num_classes)
    
    model_path = os.path.join(output_dir, 'classifier.keras')

    
    # Phase 1: Train top layers
    print("Starting Phase 1: Training top layers...")
    model.compile(
        optimizer=tf.keras.optimizers.AdamW(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )
    history1 = model.fit(
        train_ds, validation_data=val_ds, epochs=epochs_phase1,
        callbacks=get_callbacks(model_path)
    )

    
    
    # Phase 2: Fine-tuning
    print("Starting Phase 2: Fine-tuning...")
    backbone.trainable = True
    model.compile(
        optimizer=tf.keras.optimizers.AdamW(learning_rate=1e-5),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )
    history2 = model.fit(
        train_ds, validation_data=val_ds, epochs=epochs_phase2,
        callbacks=get_callbacks(model_path)
    )
    
    # Metadata
    metadata = {
        "classes": train_ds.class_names,
        "input_shape": [224, 224, 3],
        "preprocessing": "None ([0, 255] range for EfficientNetV2B0)"
    }
    with open(os.path.join(output_dir, 'metadata.json'), 'w') as f:
        json.dump(metadata, f, indent=4)
        
    log_experiment("results/experiments", {
        "model": "classification",
        "phase1_epochs": epochs_phase1,
        "phase2_epochs": epochs_phase2,
        "classes": train_ds.class_names
    })
    
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", type=str, default="data/processed/classification")
    parser.add_argument("--output_dir", type=str, default="models/classification")
    parser.add_argument("--phase1", type=int, default=5)
    parser.add_argument("--phase2", type=int, default=10)
    args = parser.parse_args()
    
    train(args.data_dir, args.output_dir, args.phase1, args.phase2)
