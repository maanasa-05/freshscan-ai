import os
import hashlib
import argparse
from pathlib import Path

def verify_downloads(data_dir="data/raw"):
    data_path = Path(data_dir)
    print(f"Verifying downloads in {data_path}...")
    
    # Check structure
    expected_dirs = [
        "fruits360",
        "ripeness/banana",
        "ripeness/mango",
        "ripeness/tomato"
    ]
    
    for d in expected_dirs:
        dir_path = data_path / d
        if not dir_path.exists():
            print(f"WARNING: Expected directory {dir_path} does not exist.")
        else:
            files = list(dir_path.rglob("*.*"))
            print(f"Found {len(files)} files in {d}.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify downloaded datasets.")
    parser.add_argument("--data_dir", type=str, default="data/raw", help="Data directory")
    args = parser.parse_args()
    verify_downloads(args.data_dir)
