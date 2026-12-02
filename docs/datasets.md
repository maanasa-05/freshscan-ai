# FreshScan AI — Datasets Guide

## Overview

FreshScan AI is trained on a combination of publicly available datasets. This document covers download instructions, expected folder structure, licensing, and how each dataset is used.

---

## 1. Fruits-360 Dataset (Classification backbone)

**Purpose:** Primary source for fruit/vegetable classification across 131 categories.

**License:** MIT

**Source:** https://github.com/fruits-360/fruits-360-original-size

**Size:** ~90,000 images across 131 classes

### Download

```bash
python scripts/data/download_fruits360.py
```

This script clones the GitHub repository into `data/raw/fruits360/`. Alternatively, download manually:

```
https://github.com/fruits-360/fruits-360-original-size
```

### Expected Structure After Download

```
data/raw/fruits360/
├── Training/
│   ├── Apple Braeburn/
│   ├── Banana/
│   ├── Mango/
│   └── ... (131 classes)
└── Test/
    ├── Apple Braeburn/
    └── ...
```

### Classes Used

The full class list is defined in `config/classes.yaml`. The dataset covers apples (20+ varieties), bananas, mangoes, oranges, lemons, strawberries, watermelons, papayas, tomatoes, potatoes, carrots, cucumbers, onions, capsicums, and many more.

---

## 2. BananaImageBD (Banana Ripeness)

**Purpose:** Banana ripeness classification — 4 stages: green, semi-ripe, ripe, overripe.

**License:** CC BY 4.0

**Source:** https://www.kaggle.com/datasets/salmansajid/bananaImageBD

**Size:** ~5,000 images, 4 classes

### Download

```bash
python scripts/data/download_ripeness.py --dataset banana
```

Or download manually from Kaggle and place under:

```
data/raw/ripeness/banana/
├── green/
├── semi_ripe/
├── ripe/
└── overripe/
```

> **Note:** Requires a Kaggle API key. Place `kaggle.json` in `~/.kaggle/`.

---

## 3. Mango Growth Stages Dataset (Mango Ripeness)

**Purpose:** Mango maturity classification — 4 stages: early_fruit, premature, mature, ripe.

**License:** CC BY 4.0

**Source:** Mendeley Data — https://data.mendeley.com/datasets/zqf3d9mj9x/1

**Size:** ~2,700 images, 4 classes

### Download

Download manually from the Mendeley link above. Place files under:

```
data/raw/ripeness/mango/
├── early_fruit/
├── premature/
├── mature/
└── ripe/
```

---

## 4. Tomato Ripeness Dataset (Tomato Ripeness)

**Purpose:** Tomato ripeness classification — 3 stages: unripe, turning, ripe.

**License:** CC BY 4.0

**Source:** Kaggle — search "tomato ripeness stages" or use:  
https://www.kaggle.com/datasets/enalis/tomato-ripeness

**Size:** ~3,000+ images, 3 classes

### Download

```bash
python scripts/data/download_ripeness.py --dataset tomato
```

Or manually:

```
data/raw/ripeness/tomato/
├── unripe/
├── turning/
└── ripe/
```

---

## Dataset Preparation Pipeline

After downloading, run the preparation pipeline:

```bash
# 1. Verify all downloads are intact
python scripts/data/verify_downloads.py

# 2. Validate images (removes corrupt/tiny files)
python scripts/data/validate_dataset.py

# 3. Create train/val/test splits
python scripts/data/prepare_dataset.py
```

### Output Structure After Preparation

```
data/prepared/
├── classification/
│   ├── train/   (80%)
│   ├── val/     (10%)
│   └── test/    (10%)
└── ripeness/
    ├── banana/
    │   ├── train/
    │   ├── val/
    │   └── test/
    ├── mango/
    │   └── ...
    └── tomato/
        └── ...
```

---

## Dataset Statistics (approximate)

| Dataset | Images | Classes | Resolution | Use |
|---------|--------|---------|------------|-----|
| Fruits-360 | ~90,000 | 131 | 100×100 | Classification |
| BananaImageBD | ~5,000 | 4 | Variable | Ripeness (Banana) |
| Mango Growth Stages | ~2,700 | 4 | Variable | Ripeness (Mango) |
| Tomato Ripeness | ~3,000 | 3 | Variable | Ripeness (Tomato) |

> **Note on Fruits-360 resolution:** The original dataset images are 100×100 px. The training pipeline upsamples to 224×224 during augmentation; EfficientNetV2B0 handles this well.

---

## Data Augmentation (applied during training)

- Random horizontal flip
- Random rotation (±15°)
- Random zoom (80–120%)
- Random brightness / contrast jitter (±20%)
- Random translation (±10%)

All augmentation is applied on-the-fly using `tf.keras.layers` augmentation pipeline inside the training script — no disk duplication.

---

## Adding New Datasets

1. Add the class names to `config/classes.yaml`
2. Place images under `data/raw/<category>/`
3. Run `prepare_dataset.py` to generate splits
4. Re-train the classifier with `training/classification/train.py`
5. If ripeness is needed, add an entry to `config/ripeness_models.yaml` and train with `training/ripeness/train.py`
