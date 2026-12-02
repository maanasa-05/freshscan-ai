# 🍎 FreshScan AI

**AI-powered fruit & vegetable recognition with visual maturity analysis.**

FreshScan AI is a full-stack computer vision application that identifies 12 supported fruit and vegetable categories and provides ripeness/maturity analysis for select categories using deep learning.

---

## 🏗️ Architecture

```
┌──────────────────────┐
│ Browser Camera/Image │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Input Validation     │
│ Resize / Normalize   │
└──────────┬───────────┘
           │
           ▼
┌─────────────────────────┐
│ Fruit/Vegetable         │
│ Classifier              │
│ EfficientNetV2B0        │
└───────────┬─────────────┘
            │
  ┌─────────┴──────────┐
  │                    │
low conf          supported class
  │                    │
  ▼                    ▼
UNKNOWN         ┌──────────────┐
                │ Ripeness     │
                │ Router       │
                └──────┬───────┘
                       │
          ┌────────────┼────────────┐
          │            │            │
       Banana        Mango       Tomato
       model         model       model
          │            │            │
          └────────────┼────────────┘
                       ▼
                 Final Result
```

### Two-Stage Modular Design

- **Model A** — EfficientNetV2B0 classifier identifies one of 12 supported categories
- **Models B/C/D** — Fruit-specific maturity models for banana, mango, and tomato
- Categories without maturity data return `ripeness_supported: false`

---

## 🍌 Supported Categories

### Fruits
| Category | Classification | Ripeness Analysis |
|----------|:-:|:-:|
| Apple | ✅ | ❌ |
| Banana | ✅ | ✅ (Green → Semi-ripe → Ripe → Overripe) |
| Mango | ✅ | ✅ (Early-fruit → Premature → Mature → Ripe) |
| Orange | ✅ | ❌ |
| Lemon | ✅ | ❌ |
| Strawberry | ✅ | ❌ |
| Watermelon | ✅ | ❌ |
| Papaya | ✅ | ❌ |

### Vegetables
| Category | Classification | Ripeness Analysis |
|----------|:-:|:-:|
| Tomato | ✅ | ✅ (Unripe → Turning → Ripe) |
| Potato | ✅ | ❌ |
| Carrot | ✅ | ❌ |
| Cucumber | ✅ | ❌ |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### Setup

```bash
# Clone and enter project
cd freshscan-ai

# Create Python virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Linux/macOS)
# source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Setup frontend
cd frontend
npm install
cd ..
```

### Run the Application

```bash
# Terminal 1 — Backend
cd backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

### Training Pipeline

```bash
# 1. Download datasets
python scripts/data/download_fruits360.py
python scripts/data/download_ripeness.py

# 2. Validate datasets
python scripts/data/validate_dataset.py

# 3. Prepare datasets
python scripts/data/prepare_dataset.py

# 4. Train classifier
python training/classification/train.py

# 5. Train ripeness models
python training/ripeness/train.py --fruit banana
python training/ripeness/train.py --fruit mango
python training/ripeness/train.py --fruit tomato

# 6. Evaluate
python evaluation/evaluate_classifier.py
python evaluation/evaluate_ripeness.py --fruit banana
python evaluation/calibrate_threshold.py
```

---

## 📁 Project Structure

```
freshscan-ai/
├── backend/          # FastAPI REST API
├── frontend/         # React + Vite + TypeScript UI
├── models/           # Trained model files (.keras)
├── data/             # Datasets (raw → processed)
├── training/         # Model training scripts
├── evaluation/       # Evaluation & calibration
├── scripts/          # Data & utility scripts
├── config/           # YAML configuration
├── results/          # Experiment results & plots
├── docs/             # Documentation
└── tests/            # Integration tests
```

---

## 🔬 Technical Details

- **Classification Model**: EfficientNetV2B0 (ImageNet pretrained, ~7.2M params, ~29MB)
- **Input Size**: 224 × 224 × 3
- **Transfer Learning**: Two-phase (frozen backbone → fine-tuning)
- **Backend**: FastAPI with automatic OpenAPI docs
- **Frontend**: React + Vite + TypeScript
- **Confidence Threshold**: Calibrated on validation data (default 0.70)

---

## 📊 Datasets & Attribution

| Dataset | License | Use |
|---------|---------|-----|
| [Fruits-360](https://github.com/fruits-360) | CC BY-SA 4.0 | Primary classification |
| [BananaImageBD](https://data.mendeley.com/datasets/ptfscwtnyz/2) | CC BY 4.0 | Banana ripeness |
| [Mango Growth Stages](https://data.mendeley.com/datasets/5snwpzdtzs/1) | CC BY 4.0 | Mango maturity |
| [Tomato Maturity](https://data.mendeley.com/datasets/s42kpg8h37/1) | CC BY 4.0 | Tomato ripeness |

---

## ⚠️ Disclaimer

FreshScan AI provides visual classification based on appearance only. It does not assess internal quality, food safety, or exact biological ripeness. Do not use predictions as the sole basis for food safety decisions.

---

## 📝 License

This project is for educational/research purposes. Dataset licenses must be respected as noted above.
