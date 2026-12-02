import os
import subprocess
import argparse
from pathlib import Path

def download_fruits360(target_dir="data/raw/fruits360"):
    target_path = Path(target_dir)
    if target_path.exists():
        print(f"Directory {target_path} already exists. Skipping download.")
        return
    
    print("Downloading Fruits-360 dataset...")
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Clone the repository
    repo_url = "https://github.com/fruits-360/fruits-360-100x100.git"
    try:
        subprocess.run(["git", "clone", repo_url, str(target_path)], check=True)
        print("Successfully downloaded Fruits-360.")
        
        # Create a simple manifest
        manifest_path = target_path / "manifest.txt"
        with open(manifest_path, "w") as f:
            f.write("Fruits-360 100x100 downloaded successfully.\n")
            f.write(f"Source: {repo_url}\n")
    except subprocess.CalledProcessError as e:
        print(f"Failed to clone repository: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download Fruits-360 dataset.")
    parser.add_argument("--target_dir", type=str, default="data/raw/fruits360", help="Target directory")
    args = parser.parse_args()
    download_fruits360(args.target_dir)
