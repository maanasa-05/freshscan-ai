from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.routes_health import router as health_router
from app.api.routes_predict import router as predict_router
from app.services.inference import inference_service
from app.utils.logging import setup_logger

logger = setup_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up FreshScan AI Backend...")
    inference_service.load_models()
    yield
    logger.info("Shutting down...")

app = FastAPI(
    title="FreshScan AI API",
    description="Fruit/vegetable classification and ripeness analysis API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_origin_regex=r"http://.*:5173",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, tags=["Health"])
app.include_router(predict_router, prefix="/api/v1", tags=["Predict"])
app.include_router(predict_router, tags=["Predict"])

