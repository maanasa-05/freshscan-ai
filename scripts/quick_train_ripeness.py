
import os
import sys
import json
import random
import logging
import argparse
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

IMG_SIZE    = (224, 224)
BATCH_SIZE  = 32
EPOCHS      = 10
LR          = 1e-3
N_IMAGES    = 200   # images per ripeness stage
SEED        = 42

random.seed(SEED)
np.random.seed(SEED)

# ── Per-fruit ripeness stage colour definitions ─────────────────────────────
# Each stage: (R_lo, R_hi, G_lo, G_hi, B_lo, B_hi)
RIPENESS_COLORS = {
    "banana": {
        "green":     (30,  80,  140, 200,  20,  60),   # unripe green
        "semi_ripe": (180, 230, 200, 240,  20,  60),   # greenish-yellow
        "ripe":      (220, 255, 210, 240,  20,  50),   # bright yellow
        "overripe":  (150, 200, 120, 170,  20,  50),   # dark brown-yellow
    },
    "mango": {
        "early_fruit": (30,  80, 130, 190,  20,  60),  # dark green
        "premature":   (100, 160, 160, 210,  20,  60), # greenish-yellow
        "mature":      (200, 240, 160, 210,  20,  60), # yellow-orange edge
        "ripe":        (210, 255, 110, 160,  10,  40), # deep orange-yellow
    },
    "tomato": {
        "unripe":  (30,  80, 130, 190,  20,  60),      # green
        "turning": (170, 220, 100, 150,  20,  50),     # orange-green
        "ripe":    (200, 255,  30,  80,  20,  60),     # bright red
    },
}


def generate_stage_images(fruit: str, stage: str, colors: tuple, out_dir: Path):
    from PIL import Image as PILImage
    Rlo, Rhi, Glo, Ghi, Blo, Bhi = colors
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = len(list(out_dir.glob("*.jpg")))
    needed = max(0, N_IMAGES - existing)
    for i in range(needed):
        r = random.randint(Rlo, Rhi)
        g = random.randint(Glo, Ghi)
        b = random.randint(Blo, Bhi)
        arr = np.full((*IMG_SIZE, 3), [r, g, b], dtype=np.uint8)
        noise = np.random.randint(-25, 25, arr.shape, dtype=np.int16)
        arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        PILImage.fromarray(arr).save(out_dir / f"{existing+i:05d}.jpg")
    logger.info(f"  [{fruit}] {stage}: {needed} images generated ({N_IMAGES} total)")


def train_ripeness_model(fruit: str, data_dir: Path, out_dir: Path):
    import tensorflow as tf

    stages = list(RIPENESS_COLORS[fruit].keys())
    logger.info(f"\n{'='*55}")
    logger.info(f"Training ripeness model: {fruit.upper()} — stages: {stages}")
    logger.info(f"{'='*55}")

    # Generate images
    fruit_data = data_dir / fruit
    for stage, colors in RIPENESS_COLORS[fruit].items():
        generate_stage_images(fruit, stage, colors, fruit_data / stage)

    # Build dataset
    train_ds = tf.keras.utils.image_dataset_from_directory(
        fruit_data,
        validation_split=0.2,
        subset="training",
        seed=SEED,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        fruit_data,
        validation_split=0.2,
        subset="validation",
        seed=SEED,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
    )
    class_names = train_ds.class_names
    n_classes   = len(class_names)
    logger.info(f"Stage order from dataset: {class_names}")

    augment = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.1),
        tf.keras.layers.RandomBrightness(0.15),
        tf.keras.layers.RandomContrast(0.15),
    ])
    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.map(lambda x, y: (augment(x, training=True), y),
                            num_parallel_calls=AUTOTUNE).prefetch(AUTOTUNE)
    val_ds   = val_ds.prefetch(AUTOTUNE)

    # Model
    base = tf.keras.applications.MobileNetV3Small(
        input_shape=(*IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
        include_preprocessing=True,
    )
    base.trainable = False

    inputs  = tf.keras.Input(shape=(*IMG_SIZE, 3))
    x       = base(inputs, training=False)
    x       = tf.keras.layers.GlobalAveragePooling2D()(x)
    x       = tf.keras.layers.Dropout(0.3)(x)
    outputs = tf.keras.layers.Dense(n_classes, activation="softmax")(x)
    model   = tf.keras.Model(inputs, outputs)

    model.compile(
        optimizer=tf.keras.optimizers.Adam(LR),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=3,
                                         restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5,
                                             patience=2, min_lr=1e-7),
    ]

    history = model.fit(train_ds, validation_data=val_ds,
                        epochs=EPOCHS, callbacks=callbacks)

    best_val = max(history.history.get("val_accuracy", [0]))
    logger.info(f"[{fruit}] Best val_accuracy: {best_val:.3f}")

    # Save model
    out_dir.mkdir(parents=True, exist_ok=True)
    save_path = out_dir / f"{fruit}.keras"
    model.save(str(save_path))
    logger.info(f"[{fruit}] Model saved → {save_path}")

    # Save metadata
    meta = {
        "fruit": fruit,
        "architecture": "MobileNetV3Small",
        "input_size": list(IMG_SIZE),
        "n_classes": n_classes,
        "class_names": class_names,
        "best_val_accuracy": float(best_val),
    }
    with open(out_dir / f"{fruit}_metadata.json", "w") as f:
        json.dump(meta, f, indent=2)

    # Update ripeness_models.yaml stage order to match training
    try:
        import yaml
        yaml_path = PROJECT_ROOT / "config" / "ripeness_models.yaml"
        with open(yaml_path) as f:
            rdata = yaml.safe_load(f) or {}
        if "stages" not in rdata:
            rdata["stages"] = {}
        rdata["stages"][fruit] = class_names
        with open(yaml_path, "w") as f:
            yaml.dump(rdata, f, default_flow_style=False)
        logger.info(f"[{fruit}] Updated ripeness_models.yaml: stages = {class_names}")
    except Exception as e:
        logger.warning(f"Could not update ripeness_models.yaml: {e}")

    return best_val, class_names


def main():
    parser = argparse.ArgumentParser(description="FreshScan AI ripeness trainer")
    parser.add_argument("--fruit", choices=["banana", "mango", "tomato", "all"],
                        default="all", help="Which fruit to train (default: all)")
    parser.add_argument("--data-dir", default=str(PROJECT_ROOT / "data" / "ripeness_train"))
    parser.add_argument("--out-dir",  default=str(PROJECT_ROOT / "models" / "ripeness"))
    args = parser.parse_args()

    fruits = list(RIPENESS_COLORS.keys()) if args.fruit == "all" else [args.fruit]
    data_dir = Path(args.data_dir)
    out_dir  = Path(args.out_dir)

    results = {}
    for fruit in fruits:
        val_acc, stages = train_ripeness_model(fruit, data_dir, out_dir)
        results[fruit] = {"val_accuracy": val_acc, "stages": stages}

    logger.info("\n" + "="*55)
    logger.info("  RIPENESS TRAINING COMPLETE")
    for fruit, info in results.items():
        logger.info(f"  {fruit:12s}: val_acc={info['val_accuracy']:.1%}  stages={info['stages']}")
    logger.info("  Restart the backend to load ripeness models.")
    logger.info("="*55)


if __name__ == "__main__":
    main()
