from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    from app.services.inference import inference_service
    return {
        "status": "ok",
        "version": "1.0.0",
        "mock_mode": inference_service.mock_mode,
        "model_loaded": inference_service.classifier is not None,
        "classifier_loaded": inference_service.classifier is not None,
        "ripeness_models_loaded": list(inference_service.ripeness_models.keys()),
    }


@router.get("/models")
def get_models():
    from app.config import settings
    return {
        "supported_classes": settings.supported_classes,
        "ripeness_supported": settings.ripeness_supported,
        "ripeness_stages": settings.ripeness_stages,
    }


@router.get("/classes")
def get_classes():
    """Return the list of supported fruit/vegetable class names."""
    from app.config import settings
    return {"classes": settings.supported_classes}


@router.get("/models/info")
def get_models_info():
    """Return model load status and ripeness model registry."""
    from app.services.inference import inference_service
    from app.config import settings
    return {
        "classifier": {
            "loaded": inference_service.classifier is not None,
            "mock_mode": inference_service.mock_mode,
        },
        "ripeness_models": {
            fruit: {"loaded": fruit in inference_service.ripeness_models}
            for fruit in settings.ripeness_supported
        },
    }

