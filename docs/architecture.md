# FreshScan AI — Architecture Overview

## System Overview

FreshScan AI is a full-stack computer vision application that classifies fruits and vegetables and detects ripeness levels. It follows a decoupled architecture: a React SPA for the UI, a FastAPI REST backend for inference, and a separate offline ML training pipeline.

```
┌─────────────────────────────────────────────────────────┐
│                      Browser (SPA)                       │
│  React + Vite + TypeScript                               │
│  ┌──────────┐  ┌─────────┐  ┌──────────┐  ┌─────────┐  │
│  │   Home   │  │ Scanner │  │ Results  │  │ History │  │
│  └──────────┘  └────┬────┘  └────┬─────┘  └─────────┘  │
│                     │            │                       │
│              Camera/Upload    POST /predict              │
└─────────────────────────────────────────────────────────┘
                             │
                    HTTP REST (port 8000)
                             │
┌─────────────────────────────────────────────────────────┐
│                   FastAPI Backend                        │
│  ┌───────────────────────────────────────────────────┐  │
│  │               routes_predict.py                   │  │
│  │         POST /predict  ←  multipart/form-data     │  │
│  └─────────────────────┬─────────────────────────────┘  │
│                        │                                 │
│         ┌──────────────▼──────────────┐                 │
│         │       InferenceService      │                  │
│         │  ┌───────────┐  ┌────────┐  │                 │
│         │  │Classifier │  │Ripeness│  │                 │
│         │  │EfficientNet│ │ Models │  │                 │
│         │  └───────────┘  └────────┘  │                 │
│         │  (Mock mode if no weights)   │                 │
│         └─────────────────────────────┘                 │
└─────────────────────────────────────────────────────────┘
                             │
                      Keras .keras files
                             │
┌─────────────────────────────────────────────────────────┐
│             Offline ML Training Pipeline                 │
│  scripts/data/   →  training/   →  evaluation/          │
│  Download        →  EfficientNet →  Calibrate            │
│  Validate        →  Fine-tune    →  Report               │
└─────────────────────────────────────────────────────────┘
```

---

## Frontend Architecture

**Technology:** Vite 8 + React 19 + TypeScript, Vanilla CSS (no framework)

```
src/
├── main.tsx              # Entry point, React DOM mount
├── App.tsx               # Router + Navigation shell
├── styles/
│   └── globals.css       # Design system: tokens, glass, utilities
├── types/
│   └── prediction.ts     # PredictionResponse, HistoryItem types
├── services/
│   └── api.ts            # fetch wrappers: predictImage(), checkHealth()
├── hooks/
│   └── useCamera.ts      # Camera stream management, capture
├── utils/
│   ├── confidence.ts     # formatConfidence(), getConfidenceColor()
│   └── history.ts        # localStorage CRUD for scan history
├── components/
│   ├── Button.tsx         # Polymorphic button (primary / secondary)
│   ├── CameraPreview.tsx  # Live <video> feed + capture overlay
│   ├── ConfidenceBar.tsx  # Animated horizontal confidence bar
│   ├── ResultCard.tsx     # Classification + ripeness result display
│   ├── ScanCard.tsx       # History list item
│   ├── LoadingState.tsx   # Skeleton / spinner during inference
│   └── ErrorState.tsx     # Error display with retry action
└── pages/
    ├── Home.tsx           # Landing: hero, features, categories
    ├── Scanner.tsx        # Camera / upload chooser
    ├── Results.tsx        # Auto-submits to backend, shows ResultCard
    └── History.tsx        # Scan history from localStorage
```

**Design system:** Dark theme (`#0A0F1C` background), emerald green (`#10B981`) primary, glassmorphism panels (`backdrop-filter: blur`), Inter typeface.

---

## Backend Architecture

**Technology:** Python 3.10+, FastAPI, Uvicorn, TensorFlow 2.13+, Pydantic v2

```
backend/
├── requirements.txt
└── app/
    ├── main.py              # FastAPI app, CORS, lifespan model loading
    ├── config.py            # Settings (loads config/ YAML files)
    ├── dependencies.py      # FastAPI DI placeholders
    ├── api/
    │   ├── routes_health.py # GET /health
    │   └── routes_predict.py # POST /predict
    ├── schemas/
    │   ├── prediction.py    # PredictionResponse, ClassificationResult, RipenessResult
    │   └── errors.py        # ErrorResponse
    ├── services/
    │   ├── inference.py     # InferenceService: load_models(), predict()
    │   ├── classifier.py    # (thin wrapper, extensible)
    │   ├── ripeness_router.py # Routes cls → ripeness model
    │   ├── preprocessing.py # PIL → NumPy tensor (224×224, EfficientNet norm)
    │   └── image_validation.py # MIME, size, dimension guards
    └── utils/
        ├── logging.py       # Structured JSON logger
        └── paths.py         # PROJECT_ROOT, MODELS_DIR, CONFIG_DIR
```

### Request Lifecycle

```
POST /predict (multipart JPEG/PNG)
  │
  ├─ image_validation.py → rejects if: not image, > 10MB, < 10px
  │
  ├─ preprocessing.py   → resize 224×224, EfficientNetV2 normalize
  │
  ├─ InferenceService.predict()
  │    ├─ classifier.predict()     → softmax over N classes
  │    ├─ confidence < threshold?  → status="unknown"
  │    └─ class in ripeness_supported? → ripeness_model.predict()
  │
  └─ PredictionResponse JSON →
       { status, classification: {label, confidence},
         ripeness: {supported, label, confidence}, message }
```

### Mock Mode

When model `.keras` files are absent (development / CI), `InferenceService` automatically enters **mock mode** — it returns realistic random predictions with a logged warning. The frontend works identically in mock mode.

---

## ML Model Architecture

### Classification Model

- **Base:** EfficientNetV2B0 (ImageNet pre-trained, frozen)
- **Head:** GlobalAveragePooling2D → Dense(256, relu) → Dropout(0.3) → Dense(N, softmax)
- **Input:** 224×224×3 RGB, EfficientNet preprocessing normalisation
- **Output:** N-class softmax (N = number of classes in `config/classes.yaml`)
- **Training strategy:** 2-phase — frozen base (10 epochs) → fine-tune top layers (10 epochs)
- **Saved as:** `models/classification/classifier.keras`

### Ripeness Models

One model per supported fruit:

| Fruit | Classes | Dataset |
|-------|---------|---------|
| Banana | green, semi_ripe, ripe, overripe | BananaImageBD |
| Mango | early_fruit, premature, mature, ripe | Mango Growth Stages (Mendeley) |
| Tomato | unripe, turning, ripe | Kaggle Fresh/Rotten + annotations |

- Same EfficientNetV2B0 backbone, 3–4 class softmax head
- Saved as: `models/ripeness/{class_name}.keras`

---

## Configuration

All runtime configuration is in `config/`:

| File | Purpose |
|------|---------|
| `config.yaml` | Thresholds, image size, training hyperparameters |
| `classes.yaml` | Ordered list of classification classes |
| `ripeness_models.yaml` | Which classes support ripeness + stage names |

---

## Data Flow

```
datasets/fruits360/    ─────┐
datasets/banana/           ├──► scripts/data/prepare_dataset.py
datasets/mango/            │         (train / val / test split)
datasets/tomato/       ────┘               │
                                           ▼
                              training/classification/train.py
                              training/ripeness/train.py
                                           │
                                           ▼
                              models/classification/classifier.keras
                              models/ripeness/banana.keras
                              models/ripeness/mango.keras
                              models/ripeness/tomato.keras
                                           │
                                           ▼
                              evaluation/*.py  →  results/
                                           │
                                           ▼
                              backend/app/services/inference.py
```
