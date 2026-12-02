"""
Quick Training Script for FreshScan AI
=======================================
Downloads a small curated subset of fruit/vegetable images from Open Images
(via TensorFlow Datasets) or falls back to synthetic augmented samples,
then trains a MobileNetV3Small classifier for fast CPU-friendly training.

Usage:
    python scripts/quick_train.py

Output:
    models/classification/classifier.keras
    models/classification/class_names.json
"""

import os
import sys
import json
import random
import shutil
import logging
import argparse
import numpy as np
from pathlib import Path

# ── resolve project root ────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# ── class list (must match config/classes.yaml) ─────────────────────────────
CLASSES = [
    "apple", "banana", "mango", "orange", "lemon",
    "strawberry", "watermelon", "tomato", "potato", "carrot",
    "cucumber", "papaya",
]

IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS_FROZEN = 8
EPOCHS_FINE   = 5
LR_FROZEN     = 1e-3
LR_FINE       = 1e-5
MIN_IMAGES_PER_CLASS = 80   # minimum to attempt training
SEED = 42

random.seed(SEED)
np.random.seed(SEED)


# ────────────────────────────────────────────────────────────────────────────
# 1.  Dataset helpers
# ────────────────────────────────────────────────────────────────────────────

def download_via_tfds(data_dir: Path) -> bool:
    """Try to load fruits from TensorFlow Datasets (tf_flowers subset + food101)."""
    try:
        import tensorflow_datasets as tfds
        logger.info("Trying tensorflow_datasets …")

        # food101 has tomato, apple, etc.
        ds, info = tfds.load("food101", split="train", with_info=True,
                              as_supervised=True, data_dir=str(data_dir / "_tfds_cache"))
        label_names = info.features["label"].names

        food101_map = {
            "apple_pie": "apple",
            "strawberry_shortcake": "strawberry",
            "carrot_cake": "carrot",
        }

        for img, lbl in ds.take(5000):
            name = label_names[lbl.numpy()]
            if name in food101_map:
                cls = food101_map[name]
                out = data_dir / cls
                out.mkdir(parents=True, exist_ok=True)
                # save
                from PIL import Image as PILImage
                import io, tensorflow as tf
                pil = PILImage.fromarray(img.numpy().astype("uint8"))
                idx = len(list(out.glob("*.jpg")))
                pil.save(out / f"{idx:05d}.jpg")

        logger.info("TFDS partial download done.")
        return True
    except Exception as e:
        logger.warning(f"TFDS failed: {e}")
        return False


def download_via_opendatasets(data_dir: Path) -> bool:
    """Try kaggle opendatasets for a small fruits dataset."""
    try:
        import opendatasets as od
        logger.info("Trying opendatasets (Kaggle) …")
        od.download("https://www.kaggle.com/datasets/sshikamaru/fruit-recognition",
                    data_dir=str(data_dir))
        return True
    except Exception as e:
        logger.warning(f"opendatasets failed: {e}")
        return False


def generate_synthetic_images(data_dir: Path):
    """
    Generate synthetic color-patch images per class with distinct hues.
    These are primitive but sufficient to verify the training pipeline works
    end-to-end.  Replace with real images for production accuracy.
    """
    logger.warning("="*60)
    logger.warning("Falling back to SYNTHETIC training data.")
    logger.warning("Accuracy will be LOW (~50-60%) on real photos.")
    logger.warning("Download real images for production use.")
    logger.warning("="*60)

    # Approximate RGB color ranges per class
    class_colors = {
        "apple":       [(180,  30,  30), (220,  60,  60)],
        "banana":      [(220, 200,  30), (255, 230,  50)],
        "mango":       [(220, 140,  20), (255, 180,  40)],
        "orange":      [(220, 120,  20), (255, 160,  40)],
        "lemon":       [(200, 220,  30), (240, 255,  60)],
        "strawberry":  [(180,  20,  50), (220,  60,  90)],
        "watermelon":  [( 30, 150,  50), ( 60, 200,  80)],
        "tomato":      [(200,  40,  40), (240,  70,  70)],
        "potato":      [(160, 130,  80), (200, 170, 110)],
        "carrot":      [(220, 100,  20), (255, 140,  40)],
        "cucumber":    [( 50, 150,  50), ( 80, 200,  80)],
        "papaya":      [(220, 150,  60), (255, 200, 100)],
    }

    from PIL import Image as PILImage
    import io

    N = 200  # images per class

    for cls in CLASSES:
        out_dir = data_dir / cls
        out_dir.mkdir(parents=True, exist_ok=True)
        existing = len(list(out_dir.glob("*.jpg")))
        needed = max(0, N - existing)
        lo, hi = class_colors.get(cls, [(100, 100, 100), (180, 180, 180)])

        for i in range(needed):
            r = random.randint(lo[0], hi[0])
            g = random.randint(lo[1], hi[1])
            b = random.randint(lo[2], hi[2])
            # Add some noise so the network sees variance
            arr = np.full((*IMG_SIZE, 3), [r, g, b], dtype=np.uint8)
            noise = np.random.randint(-30, 30, arr.shape, dtype=np.int16)
            arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
            img = PILImage.fromarray(arr)
            img.save(out_dir / f"{existing+i:05d}.jpg")

        logger.info(f"  {cls}: generated {needed} synthetic images (total {N})")


# ────────────────────────────────────────────────────────────────────────────
# 2.  Check for real Fruits-360 data already on disk
# ────────────────────────────────────────────────────────────────────────────

def find_existing_data(data_dir: Path) -> dict:
    """
    Scan for images already present under data/raw or data/processed.
    Returns {class_name: [path, ...]} for any class that has images.
    """
    found = {}
    search_roots = [
        PROJECT_ROOT / "data" / "raw",
        PROJECT_ROOT / "data" / "processed",
        PROJECT_ROOT / "data" / "interim",
        data_dir,
    ]

    for root in search_roots:
        if not root.exists():
            continue
        for cls in CLASSES:
            if cls in found:
                continue
            # Exact match
            cls_dir = root / cls
            if cls_dir.exists():
                imgs = list(cls_dir.glob("*.jpg")) + list(cls_dir.glob("*.jpeg")) + list(cls_dir.glob("*.png"))
                if imgs:
                    found[cls] = imgs
                    continue
            # Case-insensitive partial match (e.g. "Apple Golden 1" → apple)
            for d in root.iterdir():
                if d.is_dir() and cls.lower() in d.name.lower():
                    imgs = list(d.glob("*.jpg")) + list(d.glob("*.jpeg")) + list(d.glob("*.png"))
                    if imgs:
                        found.setdefault(cls, [])
                        found[cls].extend(imgs)

    return found


# ────────────────────────────────────────────────────────────────────────────
# 3.  Build tf.data pipeline
# ────────────────────────────────────────────────────────────────────────────

def build_dataset(data_dir: Path, validation_split=0.2):
    import tensorflow as tf

    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=validation_split,
        subset="training",
        seed=SEED,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=validation_split,
        subset="validation",
        seed=SEED,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
    )
    class_names = train_ds.class_names
    n_classes = len(class_names)

    # Augmentation
    augment = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.15),
        tf.keras.layers.RandomZoom(0.1),
        tf.keras.layers.RandomBrightness(0.1),
        tf.keras.layers.RandomContrast(0.1),
    ])

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.map(lambda x, y: (augment(x, training=True), y),
                            num_parallel_calls=AUTOTUNE).prefetch(AUTOTUNE)
    val_ds   = val_ds.prefetch(AUTOTUNE)

    return train_ds, val_ds, class_names, n_classes


# ────────────────────────────────────────────────────────────────────────────
# 4.  Model definition — MobileNetV3Small (fast on CPU)
# ────────────────────────────────────────────────────────────────────────────

def build_model(n_classes: int, trainable_base: bool = False):
    import tensorflow as tf

    base = tf.keras.applications.MobileNetV3Small(
        input_shape=(*IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
        include_preprocessing=True,   # handles [0,255] → internal scaling
    )
    base.trainable = trainable_base

    inputs  = tf.keras.Input(shape=(*IMG_SIZE, 3))
    x       = base(inputs, training=False)
    x       = tf.keras.layers.GlobalAveragePooling2D()(x)
    x       = tf.keras.layers.Dropout(0.3)(x)
    outputs = tf.keras.layers.Dense(n_classes, activation="softmax")(x)

    model = tf.keras.Model(inputs, outputs)
    return model, base


# ────────────────────────────────────────────────────────────────────────────
# 5.  Training
# ────────────────────────────────────────────────────────────────────────────

def train(data_dir: Path, out_dir: Path):
    import tensorflow as tf

    logger.info("Building tf.data pipelines …")
    train_ds, val_ds, class_names, n_classes = build_dataset(data_dir)
    logger.info(f"Classes found: {class_names}  (n={n_classes})")

    out_dir.mkdir(parents=True, exist_ok=True)

    # Save class mapping
    class_map = {i: name for i, name in enumerate(class_names)}
    with open(out_dir / "class_names.json", "w") as f:
        json.dump(class_map, f, indent=2)
    logger.info(f"Class map saved → {out_dir / 'class_names.json'}")

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=3,
                                         restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5,
                                             patience=2, min_lr=1e-7),
    ]

    # ── Phase 1: train head only ────────────────────────────────────────────
    logger.info("Phase 1: Training classification head (base frozen) …")
    model, base = build_model(n_classes, trainable_base=False)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(LR_FROZEN),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary(print_fn=logger.info)

    history1 = model.fit(
        train_ds, validation_data=val_ds,
        epochs=EPOCHS_FROZEN,
        callbacks=callbacks,
    )
    best_val1 = max(history1.history.get("val_accuracy", [0]))
    logger.info(f"Phase 1 best val_accuracy: {best_val1:.3f}")

    # ── Phase 2: fine-tune top layers ───────────────────────────────────────
    logger.info("Phase 2: Fine-tuning last 20 layers of base …")
    base.trainable = True
    for layer in base.layers[:-20]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(LR_FINE),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    history2 = model.fit(
        train_ds, validation_data=val_ds,
        epochs=EPOCHS_FINE,
        callbacks=callbacks,
    )
    best_val2 = max(history2.history.get("val_accuracy", [0]))
    logger.info(f"Phase 2 best val_accuracy: {best_val2:.3f}")

    # ── Save ─────────────────────────────────────────────────────────────────
    save_path = out_dir / "classifier.keras"
    model.save(str(save_path))
    logger.info(f"Model saved → {save_path}")

    # Save metadata
    meta = {
        "architecture": "MobileNetV3Small",
        "input_size": list(IMG_SIZE),
        "input_range": [0, 255],
        "n_classes": n_classes,
        "class_names": class_names,
        "phase1_best_val_accuracy": float(best_val1),
        "phase2_best_val_accuracy": float(best_val2),
        "training_data": str(data_dir),
    }
    with open(out_dir / "classifier_metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    logger.info(f"Metadata saved → {out_dir / 'classifier_metadata.json'}")

    return save_path, best_val2, class_names


# ────────────────────────────────────────────────────────────────────────────
# 6.  Update inference service to use new class order
# ────────────────────────────────────────────────────────────────────────────

def update_inference_class_order(class_names: list):
    """
    Patch config/classes.yaml so the class order matches the trained model.
    """
    import yaml
    yaml_path = PROJECT_ROOT / "config" / "classes.yaml"
    try:
        data = {"classes": list(class_names)}
        with open(yaml_path, "w") as f:
            yaml.dump(data, f, default_flow_style=False)
        logger.info(f"Updated {yaml_path} with trained class order: {class_names}")
    except Exception as e:
        logger.warning(f"Could not update classes.yaml: {e}")


# ────────────────────────────────────────────────────────────────────────────
# 7.  Entrypoint
# ────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="FreshScan AI quick trainer")
    parser.add_argument("--data-dir",  default=str(PROJECT_ROOT / "data" / "quick_train"),
                        help="Directory where training images are placed/generated")
    parser.add_argument("--out-dir",   default=str(PROJECT_ROOT / "models" / "classification"),
                        help="Directory to save the trained model")
    parser.add_argument("--synthetic", action="store_true",
                        help="Force synthetic data generation even if real images found")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    out_dir  = Path(args.out_dir)

    # ── Check for existing data ──────────────────────────────────────────────
    logger.info("Scanning for existing image data …")
    existing = find_existing_data(data_dir)
    classes_with_data = [c for c, imgs in existing.items() if len(imgs) >= MIN_IMAGES_PER_CLASS]

    if not args.synthetic and len(classes_with_data) >= len(CLASSES) // 2:
        logger.info(f"Found existing data for {len(classes_with_data)} classes. Using it.")
        # Copy into data_dir in expected structure
        for cls in classes_with_data:
            dest = data_dir / cls
            dest.mkdir(parents=True, exist_ok=True)
            for p in existing[cls][:300]:   # cap at 300 per class for speed
                try:
                    shutil.copy2(p, dest / p.name)
                except Exception:
                    pass
        # Fill missing classes with synthetic data
        missing = [c for c in CLASSES if c not in classes_with_data]
        if missing:
            logger.info(f"Generating synthetic data for missing classes: {missing}")
            generate_synthetic_images(data_dir)
    else:
        generate_synthetic_images(data_dir)

    # ── Verify we have enough data ───────────────────────────────────────────
    ready = []
    for cls in CLASSES:
        d = data_dir / cls
        if d.exists():
            n = len(list(d.glob("*.jpg")) + list(d.glob("*.jpeg")) + list(d.glob("*.png")))
            if n >= MIN_IMAGES_PER_CLASS:
                ready.append(cls)
                logger.info(f"  ✓ {cls}: {n} images")
            else:
                logger.warning(f"  ✗ {cls}: only {n} images (need {MIN_IMAGES_PER_CLASS})")
        else:
            logger.warning(f"  ✗ {cls}: directory missing")

    if len(ready) < 2:
        logger.error("Not enough classes with data. Aborting.")
        sys.exit(1)

    # ── Train ────────────────────────────────────────────────────────────────
    logger.info(f"\nStarting training on {len(ready)} classes …")
    save_path, best_acc, class_names = train(data_dir, out_dir)

    # ── Update class config ──────────────────────────────────────────────────
    update_inference_class_order(class_names)

    logger.info("\n" + "="*60)
    logger.info(f"  TRAINING COMPLETE")
    logger.info(f"  Model saved  : {save_path}")
    logger.info(f"  Best val acc : {best_acc:.1%}")
    logger.info(f"  Classes      : {class_names}")
    if best_acc < 0.6:
        logger.warning("  Accuracy is low — model was trained on SYNTHETIC data.")
        logger.warning("  For real-world accuracy, supply actual fruit/vegetable images.")
    logger.info("  Restart the backend and Mock Mode will turn off automatically.")
    logger.info("="*60)


if __name__ == "__main__":
    main()
