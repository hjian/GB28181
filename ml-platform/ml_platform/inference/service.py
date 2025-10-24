"""Inference service for ML Platform."""

import time
import uuid
import torch
import torch.nn as nn
import onnxruntime as ort
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from collections import OrderedDict
import threading

from ..common.logger import setup_logger
from ..common.database import DatabaseManager, InferenceLog


logger = setup_logger("inference_service")


class ModelCache:
    """LRU cache for loaded models."""
    
    def __init__(self, max_size: int = 5):
        """
        Initialize model cache.
        
        Args:
            max_size: Maximum number of models to cache
        """
        self.max_size = max_size
        self.cache: OrderedDict = OrderedDict()
        self.lock = threading.Lock()
    
    def get(self, key: str) -> Optional[Any]:
        """Get model from cache."""
        with self.lock:
            if key in self.cache:
                # Move to end (most recently used)
                self.cache.move_to_end(key)
                return self.cache[key]
            return None
    
    def put(self, key: str, model: Any):
        """Put model in cache."""
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)
            else:
                self.cache[key] = model
                if len(self.cache) > self.max_size:
                    # Remove least recently used
                    self.cache.popitem(last=False)


class InferenceService:
    """Service for model inference."""
    
    def __init__(
        self,
        db_manager: DatabaseManager,
        model_dir: str,
        device: str = "cuda",
        cache_size: int = 5,
        optimization_backend: str = "onnxruntime"
    ):
        """
        Initialize inference service.
        
        Args:
            db_manager: Database manager instance
            model_dir: Directory containing models
            device: Device to use (cuda/cpu)
            cache_size: Number of models to cache
            optimization_backend: Backend for optimization (onnxruntime/tensorrt)
        """
        self.db_manager = db_manager
        self.model_dir = Path(model_dir)
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        self.cache = ModelCache(max_size=cache_size)
        self.optimization_backend = optimization_backend
        
        # Setup ONNX Runtime
        if device == "cuda" and torch.cuda.is_available():
            self.ort_providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
        else:
            self.ort_providers = ['CPUExecutionProvider']
        
        logger.info(
            f"Inference service initialized - Device: {self.device}, "
            f"Backend: {optimization_backend}, Providers: {self.ort_providers}"
        )
    
    def load_pytorch_model(
        self,
        model: nn.Module,
        model_path: str
    ) -> nn.Module:
        """
        Load PyTorch model from checkpoint.
        
        Args:
            model: Model architecture
            model_path: Path to model weights
        
        Returns:
            Loaded model
        """
        cache_key = f"pytorch_{model_path}"
        cached_model = self.cache.get(cache_key)
        
        if cached_model is not None:
            logger.info(f"Using cached model: {model_path}")
            return cached_model
        
        logger.info(f"Loading PyTorch model: {model_path}")
        model.load_state_dict(torch.load(model_path, map_location=self.device))
        model = model.to(self.device)
        model.eval()
        
        self.cache.put(cache_key, model)
        return model
    
    def load_onnx_model(self, model_path: str) -> ort.InferenceSession:
        """
        Load ONNX model.
        
        Args:
            model_path: Path to ONNX model
        
        Returns:
            ONNX Runtime session
        """
        cache_key = f"onnx_{model_path}"
        cached_session = self.cache.get(cache_key)
        
        if cached_session is not None:
            logger.info(f"Using cached ONNX model: {model_path}")
            return cached_session
        
        logger.info(f"Loading ONNX model: {model_path}")
        session = ort.InferenceSession(model_path, providers=self.ort_providers)
        
        self.cache.put(cache_key, session)
        return session
    
    def predict_pytorch(
        self,
        model: nn.Module,
        input_data: torch.Tensor
    ) -> np.ndarray:
        """
        Run inference with PyTorch model.
        
        Args:
            model: PyTorch model
            input_data: Input tensor
        
        Returns:
            Predictions as numpy array
        """
        with torch.no_grad():
            input_data = input_data.to(self.device)
            output = model(input_data)
            return output.cpu().numpy()
    
    def predict_onnx(
        self,
        session: ort.InferenceSession,
        input_data: np.ndarray
    ) -> np.ndarray:
        """
        Run inference with ONNX model.
        
        Args:
            session: ONNX Runtime session
            input_data: Input array
        
        Returns:
            Predictions as numpy array
        """
        input_name = session.get_inputs()[0].name
        output_name = session.get_outputs()[0].name
        
        result = session.run([output_name], {input_name: input_data})
        return result[0]
    
    def predict(
        self,
        model_name: str,
        model_version: str,
        input_data: np.ndarray,
        model_type: str = "onnx"
    ) -> Dict[str, Any]:
        """
        Run prediction.
        
        Args:
            model_name: Name of the model
            model_version: Model version
            input_data: Input data
            model_type: Type of model (pytorch/onnx)
        
        Returns:
            Prediction results
        """
        request_id = str(uuid.uuid4())
        start_time = time.time()
        
        try:
            if model_type == "onnx":
                model_path = self.model_dir / f"{model_name}_{model_version}.onnx"
                session = self.load_onnx_model(str(model_path))
                predictions = self.predict_onnx(session, input_data)
            else:
                # For PyTorch, you'd need to pass the model architecture
                raise NotImplementedError("PyTorch inference requires model architecture")
            
            latency_ms = (time.time() - start_time) * 1000
            
            # Log inference
            self._log_inference(
                request_id=request_id,
                model_name=model_name,
                model_version=model_version,
                latency_ms=latency_ms,
                batch_size=input_data.shape[0],
                input_shape=str(input_data.shape),
                status="success"
            )
            
            logger.info(
                f"Inference completed - Model: {model_name}:{model_version}, "
                f"Latency: {latency_ms:.2f}ms"
            )
            
            return {
                "request_id": request_id,
                "predictions": predictions.tolist(),
                "latency_ms": latency_ms,
                "model_name": model_name,
                "model_version": model_version
            }
        
        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            logger.error(f"Inference failed: {str(e)}")
            
            self._log_inference(
                request_id=request_id,
                model_name=model_name,
                model_version=model_version,
                latency_ms=latency_ms,
                batch_size=input_data.shape[0],
                input_shape=str(input_data.shape),
                status="failed",
                error_message=str(e)
            )
            
            raise
    
    def batch_predict(
        self,
        model_name: str,
        model_version: str,
        input_batch: List[np.ndarray],
        model_type: str = "onnx"
    ) -> List[Dict[str, Any]]:
        """
        Run batch prediction.
        
        Args:
            model_name: Name of the model
            model_version: Model version
            input_batch: List of input arrays
            model_type: Type of model
        
        Returns:
            List of prediction results
        """
        # Stack inputs into batch
        batched_input = np.stack(input_batch, axis=0)
        
        result = self.predict(
            model_name=model_name,
            model_version=model_version,
            input_data=batched_input,
            model_type=model_type
        )
        
        # Split results
        predictions = result["predictions"]
        results = []
        
        for i, pred in enumerate(predictions):
            results.append({
                "index": i,
                "prediction": pred,
                "request_id": f"{result['request_id']}_{i}"
            })
        
        return results
    
    def _log_inference(
        self,
        request_id: str,
        model_name: str,
        model_version: str,
        latency_ms: float,
        batch_size: int,
        input_shape: str,
        status: str,
        error_message: Optional[str] = None
    ):
        """Log inference request to database."""
        try:
            with self.db_manager.get_session() as session:
                log = InferenceLog(
                    request_id=request_id,
                    model_name=model_name,
                    model_version=model_version,
                    latency_ms=latency_ms,
                    batch_size=batch_size,
                    input_shape=input_shape,
                    status=status,
                    error_message=error_message
                )
                session.add(log)
                session.commit()
        except Exception as e:
            logger.error(f"Failed to log inference: {str(e)}")
    
    def get_inference_stats(
        self,
        model_name: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get inference statistics.
        
        Args:
            model_name: Optional model name filter
            start_time: Start time filter
            end_time: End time filter
        
        Returns:
            Inference statistics
        """
        with self.db_manager.get_session() as session:
            query = session.query(InferenceLog)
            
            if model_name:
                query = query.filter(InferenceLog.model_name == model_name)
            if start_time:
                query = query.filter(InferenceLog.created_at >= start_time)
            if end_time:
                query = query.filter(InferenceLog.created_at <= end_time)
            
            logs = query.all()
            
            if not logs:
                return {"total_requests": 0}
            
            latencies = [log.latency_ms for log in logs if log.latency_ms]
            success_count = sum(1 for log in logs if log.status == "success")
            
            return {
                "total_requests": len(logs),
                "successful_requests": success_count,
                "failed_requests": len(logs) - success_count,
                "avg_latency_ms": sum(latencies) / len(latencies) if latencies else 0,
                "min_latency_ms": min(latencies) if latencies else 0,
                "max_latency_ms": max(latencies) if latencies else 0,
                "p95_latency_ms": sorted(latencies)[int(len(latencies) * 0.95)] if latencies else 0
            }
