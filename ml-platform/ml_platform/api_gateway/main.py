"""API Gateway for ML Platform."""

import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import numpy as np
from PIL import Image
import io

from ..common.config import get_config, Config
from ..common.database import get_db_manager, DatabaseManager
from ..common.logger import setup_logger
from ..training.service import TrainingService
from ..inference.service import InferenceService
from ..model_management.registry import ModelRegistry


logger = setup_logger("api_gateway")


# Pydantic models for API
class TrainingJobRequest(BaseModel):
    """Training job request model."""
    model_type: str
    dataset: str
    hyperparameters: Dict[str, Any]


class TrainingJobResponse(BaseModel):
    """Training job response model."""
    job_id: str
    status: str
    message: str


class InferenceRequest(BaseModel):
    """Inference request model."""
    model_name: str
    model_version: str = "latest"
    input_data: List[List[float]]


class InferenceResponse(BaseModel):
    """Inference response model."""
    request_id: str
    predictions: List[Any]
    latency_ms: float


class ModelRegistrationRequest(BaseModel):
    """Model registration request."""
    model_name: str
    model_type: str
    framework: str = "pytorch"
    metrics: Optional[Dict[str, float]] = None
    metadata: Optional[Dict[str, Any]] = None


class ModelVersionResponse(BaseModel):
    """Model version response."""
    model_name: str
    version: str
    model_type: str
    framework: str
    metrics: Dict[str, float]
    created_at: str


# Dependency injection
def get_training_service() -> TrainingService:
    """Get training service instance."""
    config = get_config()
    db_manager = get_db_manager(config.database.url)
    return TrainingService(
        db_manager=db_manager,
        checkpoint_dir=config.training.checkpoint_dir,
        mlflow_tracking_uri=config.model_management.mlflow.get("tracking_uri")
    )


def get_inference_service() -> InferenceService:
    """Get inference service instance."""
    config = get_config()
    db_manager = get_db_manager(config.database.url)
    return InferenceService(
        db_manager=db_manager,
        model_dir=config.model_management.storage.get("bucket", "/data/models"),
        device=config.inference.device,
        cache_size=config.inference.model_cache_size,
        optimization_backend=config.inference.optimization.get("backend", "onnxruntime")
    )


def get_model_registry() -> ModelRegistry:
    """Get model registry instance."""
    config = get_config()
    db_manager = get_db_manager(config.database.url)
    return ModelRegistry(
        db_manager=db_manager,
        storage_path=config.model_management.storage.get("bucket", "/data/models"),
        mlflow_tracking_uri=config.model_management.mlflow.get("tracking_uri")
    )


# Create FastAPI app
app = FastAPI(
    title="ML Platform API",
    description="训推一体化机器学习平台 API",
    version="1.0.0"
)

# Add CORS middleware
config = get_config()
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.api_gateway.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ml-platform"}


# Training endpoints
@app.post("/api/v1/training/jobs", response_model=TrainingJobResponse)
async def create_training_job(
    request: TrainingJobRequest,
    training_service: TrainingService = Depends(get_training_service)
):
    """
    Create a new training job.
    
    Args:
        request: Training job parameters
        training_service: Training service instance
    
    Returns:
        Training job information
    """
    try:
        job_id = training_service.create_training_job(
            model_type=request.model_type,
            dataset=request.dataset,
            hyperparameters=request.hyperparameters
        )
        
        return TrainingJobResponse(
            job_id=job_id,
            status="pending",
            message="Training job created successfully"
        )
    except Exception as e:
        logger.error(f"Failed to create training job: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/training/jobs/{job_id}")
async def get_training_job_status(
    job_id: str,
    training_service: TrainingService = Depends(get_training_service)
):
    """
    Get training job status.
    
    Args:
        job_id: Training job ID
        training_service: Training service instance
    
    Returns:
        Job status information
    """
    try:
        status = training_service.get_job_status(job_id)
        return status
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get job status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Inference endpoints
@app.post("/api/v1/inference/predict", response_model=InferenceResponse)
async def predict(
    request: InferenceRequest,
    inference_service: InferenceService = Depends(get_inference_service)
):
    """
    Run model inference.
    
    Args:
        request: Inference request
        inference_service: Inference service instance
    
    Returns:
        Prediction results
    """
    try:
        input_array = np.array(request.input_data, dtype=np.float32)
        
        result = inference_service.predict(
            model_name=request.model_name,
            model_version=request.model_version,
            input_data=input_array,
            model_type="onnx"
        )
        
        return InferenceResponse(
            request_id=result["request_id"],
            predictions=result["predictions"],
            latency_ms=result["latency_ms"]
        )
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/inference/predict/image")
async def predict_image(
    file: UploadFile = File(...),
    model_name: str = "resnet50",
    model_version: str = "latest",
    inference_service: InferenceService = Depends(get_inference_service)
):
    """
    Run inference on uploaded image.
    
    Args:
        file: Uploaded image file
        model_name: Model name
        model_version: Model version
        inference_service: Inference service instance
    
    Returns:
        Prediction results
    """
    try:
        # Read and preprocess image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize and normalize (example for ImageNet models)
        image = image.resize((224, 224))
        img_array = np.array(image, dtype=np.float32) / 255.0
        img_array = np.transpose(img_array, (2, 0, 1))  # HWC to CHW
        img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
        
        result = inference_service.predict(
            model_name=model_name,
            model_version=model_version,
            input_data=img_array,
            model_type="onnx"
        )
        
        return {
            "request_id": result["request_id"],
            "predictions": result["predictions"],
            "latency_ms": result["latency_ms"],
            "filename": file.filename
        }
    except Exception as e:
        logger.error(f"Image prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/inference/stats")
async def get_inference_stats(
    model_name: Optional[str] = None,
    inference_service: InferenceService = Depends(get_inference_service)
):
    """
    Get inference statistics.
    
    Args:
        model_name: Optional model name filter
        inference_service: Inference service instance
    
    Returns:
        Inference statistics
    """
    try:
        stats = inference_service.get_inference_stats(model_name=model_name)
        return stats
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Model management endpoints
@app.get("/api/v1/models")
async def list_models(
    registry: ModelRegistry = Depends(get_model_registry)
):
    """
    List all registered models.
    
    Args:
        registry: Model registry instance
    
    Returns:
        List of model names
    """
    try:
        models = registry.list_models()
        return {"models": models}
    except Exception as e:
        logger.error(f"Failed to list models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/models/{model_name}/versions")
async def list_model_versions(
    model_name: str,
    limit: int = 10,
    registry: ModelRegistry = Depends(get_model_registry)
):
    """
    List versions of a model.
    
    Args:
        model_name: Model name
        limit: Maximum number of versions
        registry: Model registry instance
    
    Returns:
        List of model versions
    """
    try:
        versions = registry.list_model_versions(model_name, limit=limit)
        return {"model_name": model_name, "versions": versions}
    except Exception as e:
        logger.error(f"Failed to list versions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/models/{model_name}/versions/{version}")
async def get_model_version(
    model_name: str,
    version: str,
    registry: ModelRegistry = Depends(get_model_registry)
):
    """
    Get specific model version.
    
    Args:
        model_name: Model name
        version: Version string
        registry: Model registry instance
    
    Returns:
        Model version information
    """
    try:
        model = registry.get_model_version(model_name, version)
        if not model:
            raise HTTPException(status_code=404, detail="Model version not found")
        
        return {
            "model_name": model.model_name,
            "version": model.version,
            "model_type": model.model_type,
            "framework": model.framework,
            "metrics": model.metrics,
            "metadata": model.metadata,
            "created_at": model.created_at.isoformat() if model.created_at else None
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get model version: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/models/{model_name}/versions/{version}/promote")
async def promote_model_to_production(
    model_name: str,
    version: str,
    registry: ModelRegistry = Depends(get_model_registry)
):
    """
    Promote model version to production.
    
    Args:
        model_name: Model name
        version: Version to promote
        registry: Model registry instance
    
    Returns:
        Success message
    """
    try:
        success = registry.promote_to_production(model_name, version)
        if not success:
            raise HTTPException(status_code=404, detail="Model version not found")
        
        return {"message": f"Model {model_name}:{version} promoted to production"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to promote model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/models/{model_name}/versions/{version}")
async def delete_model_version(
    model_name: str,
    version: str,
    registry: ModelRegistry = Depends(get_model_registry)
):
    """
    Delete model version.
    
    Args:
        model_name: Model name
        version: Version to delete
        registry: Model registry instance
    
    Returns:
        Success message
    """
    try:
        success = registry.delete_model_version(model_name, version)
        if not success:
            raise HTTPException(status_code=404, detail="Model version not found")
        
        return {"message": f"Model {model_name}:{version} deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """Run the API server."""
    config = get_config()
    
    # Initialize database
    db_manager = get_db_manager(config.database.url)
    db_manager.create_tables()
    logger.info("Database tables created")
    
    # Start server
    uvicorn.run(
        "ml_platform.api_gateway.main:app",
        host=config.api_gateway.host,
        port=config.api_gateway.port,
        workers=config.api_gateway.workers,
        log_level=config.api_gateway.log_level
    )


if __name__ == "__main__":
    main()
