from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.schemas.prediction import PredictionResponse
from app.schemas.errors import ErrorResponse
from app.services.image_validation import validate_image
from app.services.inference import inference_service
from app.utils.logging import setup_logger

logger = setup_logger(__name__)
router = APIRouter()

@router.post("/predict", response_model=PredictionResponse)
async def predict_image(file: UploadFile = File(...)):
    try:
        image = await validate_image(file)
    except ValueError as e:
        err_parts = str(e).split(": ", 1)
        err_code = err_parts[0] if len(err_parts) > 1 else "INVALID_IMAGE"
        err_msg = err_parts[1] if len(err_parts) > 1 else str(e)
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(error_code=err_code, message=err_msg).model_dump()
        )
    except Exception as e:
        logger.error(f"Error during validation: {e}")
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(error_code="INTERNAL_ERROR", message=str(e)).model_dump()
        )
        
    try:
        result = inference_service.predict(image)
        
        status = result.get("status", "success")
        msg = "Analysis complete." if status == "success" else "Item not recognized with high confidence."
        
        return PredictionResponse(
            status=status,
            classification=result["classification"],
            ripeness=result["ripeness"],
            message=msg
        )
    except ValueError as e:
        err_parts = str(e).split(": ", 1)
        err_code = err_parts[0] if len(err_parts) > 1 else "INFERENCE_ERROR"
        err_msg = err_parts[1] if len(err_parts) > 1 else str(e)
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(error_code=err_code, message=err_msg).model_dump()
        )
    except Exception as e:
        logger.error(f"Error during prediction: {e}")
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(error_code="INTERNAL_ERROR", message="An unexpected error occurred.").model_dump()
        )
