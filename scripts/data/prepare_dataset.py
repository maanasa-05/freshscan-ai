import os
import json
import argparse
import shutil
import random
from pathlib import Path
from collections import defaultdict

SUPPORTED_CLASSES = [
    "apple", "banana", "mango", "orange", "lemon", "strawberry",
    "watermelon", "papaya", "tomato", "potato", "carrot", "cucumber"
]

def map_class(raw_class):
    raw_lower = raw_class.lower()
    for sc in SUPPORTED_CLASSES:
        if sc in raw_lower:
            return sc
    return None

def prepare_dataset(raw_dir="data/raw/fruits360", processed_dir="data/processed/classification"):
    raw_path = Path(raw_dir)
    processed_path = Path(processed_dir)
    
    print("Preparing classification dataset...")
    # Map classes
    class_mapping = {}
    
    train_dir = raw_path / "Training"
    if not train_dir.exists():
        print(f"Warning: {train_dir} not found. Skipping preparation.")
        return
        
    splits = {"train": 0.7, "val": 0.15, "test": 0.15}
    
    for split in splits:
        for sc in SUPPORTED_CLASSES:
            (processed_path / split / sc).mkdir(parents=True, exist_ok=True)
            
    for class_folder in os.listdir(train_dir):
        mapped = map_class(class_folder)
        if mapped:
            class_mapping[class_folder] = mapped
            src_folder = train_dir / class_folder
            files = list(src_folder.glob("*.*"))
            random.shuffle(files)
            
            n = len(files)
            n_train = int(n * splits["train"])
            n_val = int(n * splits["val"])
            
            train_files = files[:n_train]
            val_files = files[n_train:n_train+n_val]
            test_files = files[n_train+n_val:]
            
            for f in train_files:
                shutil.copy(f, processed_path / "train" / mapped / f.name)
            for f in val_files:
                shutil.copy(f, processed_path / "val" / mapped / f.name)
            for f in test_files:
                shutil.copy(f, processed_path / "test" / mapped / f.name)
                
    with open(processed_path / "class_mapping.json", "w") as f:
        json.dump(class_mapping, f, indent=4)
    print("Dataset prepared and split successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare and split dataset.")
    parser.add_argument("--raw_dir", type=str, default="data/raw/fruits360", help="Raw dataset directory")
    parser.add_argument("--processed_dir", type=str, default="data/processed/classification", help="Processed dataset directory")
    args = parser.parse_args()
    
    random.seed(42)
    prepare_dataset(args.raw_dir, args.processed_dir)
