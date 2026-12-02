import os
import argparse
import json
from pathlib import Path
from PIL import Image
from collections import defaultdict

def validate_dataset(data_dir="data/raw", results_dir="results/data_validation"):
    data_path = Path(data_dir)
    results_path = Path(results_dir)
    results_path.mkdir(parents=True, exist_ok=True)
    
    print("Validating datasets...")
    stats = {"corrupt_files": [], "class_distribution": defaultdict(int)}
    
    for root, _, files in os.walk(data_path):
        for f in files:
            if not f.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            
            file_path = os.path.join(root, f)
            class_name = os.path.basename(root)
            stats["class_distribution"][class_name] += 1
            
            try:
                with Image.open(file_path) as img:
                    img.verify()
            except Exception as e:
                stats["corrupt_files"].append(file_path)
    
    print(f"Found {len(stats['corrupt_files'])} corrupt files.")
    
    with open(results_path / "validation_report.json", "w") as f:
        json.dump(stats, f, indent=4)
        
    print(f"Validation report saved to {results_path / 'validation_report.json'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate dataset images.")
    parser.add_argument("--data_dir", type=str, default="data/raw", help="Data directory")
    parser.add_argument("--results_dir", type=str, default="results/data_validation", help="Results directory")
    args = parser.parse_args()
    validate_dataset(args.data_dir, args.results_dir)
