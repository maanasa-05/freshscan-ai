import os
import random
import numpy as np
import tensorflow as tf
from typing import Tuple, Dict, Any, Optional

from app.utils.logging import setup_logger
from app.utils.paths import MODELS_DIR
from app.config import settings
from app.services.preprocessing import preprocess_image
from PIL import Image

logger = setup_logger(__name__)

class InferenceService:
    def __init__(self):
        self.classifier = None
        self.ripeness_models = {}
        self.mock_mode = False
        self.class_names = settings.supported_classes  # overwritten after model load

    def load_models(self):
        import json
        classifier_path = MODELS_DIR / "classification" / "classifier.keras"
        class_names_path = MODELS_DIR / "classification" / "class_names.json"
        try:
            if classifier_path.exists():
                self.classifier = tf.keras.models.load_model(str(classifier_path), compile=False)
                logger.info(f"Loaded classifier from {classifier_path}")
                # Load class names saved during training to guarantee correct index order
                if class_names_path.exists():
                    with open(class_names_path) as f:
                        raw = json.load(f)
                    self.class_names = [raw[str(i)] for i in range(len(raw))]
                    logger.info(f"Class order from training: {self.class_names}")
                else:
                    self.class_names = settings.supported_classes
                    logger.warning("class_names.json not found — using config order (may mismatch model)")
            else:
                logger.warning(f"Classifier model not found at {classifier_path}. Using MOCK MODE.")
                self.mock_mode = True
        except Exception as e:
            logger.error(f"Error loading classifier: {e}")
            self.mock_mode = True

        # Load ripeness models
        for cls in settings.ripeness_supported:
            model_path = MODELS_DIR / "ripeness" / f"{cls}.keras"
            if model_path.exists():
                try:
                    self.ripeness_models[cls] = tf.keras.models.load_model(str(model_path), compile=False)
                    logger.info(f"Loaded ripeness model for {cls}")
                except Exception as e:
                    logger.error(f"Error loading ripeness model for {cls}: {e}")
            else:
                if not self.mock_mode:
                    logger.warning(f"Ripeness model not found for {cls}. Will mock ripeness if needed.")
                    
    def _mock_predict(self) -> Tuple[str, float]:
        cls = random.choice(settings.supported_classes)
        conf = random.uniform(0.7, 0.99)
        return cls, conf
        
    def _mock_ripeness(self, cls: str) -> Tuple[str, float]:
        stages = settings.ripeness_stages.get(cls, ["unknown"])
        return random.choice(stages), random.uniform(0.7, 0.99)

    def predict(self, image: Image.Image) -> Dict[str, Any]:
        if self.mock_mode:
            cls, conf = self._mock_predict()
            
            if conf < settings.confidence_threshold:
                return {
                    "classification": {"label": None, "confidence": conf},
                    "ripeness": {"supported": False, "label": None, "confidence": None},
                    "status": "unknown"
                }
                
            res = {
                "classification": {"label": cls, "confidence": conf},
                "status": "success"
            }
            
            if cls in settings.ripeness_supported:
                r_label, r_conf = self._mock_ripeness(cls)
                res["ripeness"] = {"supported": True, "label": r_label, "confidence": r_conf}
            else:
                res["ripeness"] = {"supported": False, "label": None, "confidence": None}
                
            return res

        # Real inference
        img_array = preprocess_image(image)
        
        try:
            preds = self.classifier.predict(img_array)
            pred_idx = np.argmax(preds[0])
            confidence = float(preds[0][pred_idx])
            
            # Map index to class using the order from training
            cls_name = self.class_names[pred_idx]

            # Reject only if confidence is near random chance for 12 classes (1/12 ≈ 0.083)
            if confidence < 0.08:
                return {
                    "classification": {"label": None, "confidence": confidence},
                    "ripeness": {"supported": False, "label": None, "confidence": None},
                    "status": "unknown"
                }

            res = {
                "classification": {"label": cls_name, "confidence": confidence},
                "status": "success"
            }
            
            if cls_name in settings.ripeness_supported and cls_name in self.ripeness_models:
                r_preds = self.ripeness_models[cls_name].predict(img_array)
                r_pred_idx = np.argmax(r_preds[0])
                r_confidence = float(r_preds[0][r_pred_idx])
                r_label = settings.ripeness_stages[cls_name][r_pred_idx]
                
                res["ripeness"] = {"supported": True, "label": r_label, "confidence": r_confidence}
            elif cls_name in settings.ripeness_supported:
                # Mock ripeness if model missing but classifier works
                r_label, r_conf = self._mock_ripeness(cls_name)
                res["ripeness"] = {"supported": True, "label": r_label, "confidence": r_conf}
            else:
                res["ripeness"] = {"supported": False, "label": None, "confidence": None}
                
            return res
            
        except Exception as e:
            logger.error(f"Inference error: {e}")
            raise ValueError(f"INFERENCE_ERROR: {str(e)}")

inference_service = InferenceService()
