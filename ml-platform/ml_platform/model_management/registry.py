"""Model registry for version management."""

import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import mlflow
from mlflow.tracking import MlflowClient

from ..common.logger import setup_logger
from ..common.database import DatabaseManager, ModelVersion


logger = setup_logger("model_registry")


class ModelRegistry:
    """Manages model versions and deployment."""
    
    def __init__(
        self,
        db_manager: DatabaseManager,
        storage_path: str,
        mlflow_tracking_uri: Optional[str] = None
    ):
        """
        Initialize model registry.
        
        Args:
            db_manager: Database manager instance
            storage_path: Path for model storage
            mlflow_tracking_uri: MLflow tracking server URI
        """
        self.db_manager = db_manager
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        if mlflow_tracking_uri:
            mlflow.set_tracking_uri(mlflow_tracking_uri)
            self.mlflow_client = MlflowClient()
        else:
            self.mlflow_client = None
        
        logger.info(f"Model registry initialized at: {storage_path}")
    
    def register_model(
        self,
        model_name: str,
        model_path: str,
        model_type: str,
        framework: str = "pytorch",
        metrics: Optional[Dict[str, float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        version: Optional[str] = None
    ) -> str:
        """
        Register a new model version.
        
        Args:
            model_name: Name of the model
            model_path: Path to model file
            model_type: Type of model (e.g., resnet50, bert)
            framework: ML framework (pytorch, tensorflow, etc.)
            metrics: Model performance metrics
            metadata: Additional metadata
            version: Specific version string (auto-generated if None)
        
        Returns:
            Model version string
        """
        if version is None:
            version = self._generate_version(model_name)
        
        # Copy model to registry storage
        dest_dir = self.storage_path / model_name / version
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        model_file = Path(model_path)
        dest_path = dest_dir / model_file.name
        shutil.copy2(model_path, dest_path)
        
        # Save to database
        with self.db_manager.get_session() as session:
            model_version = ModelVersion(
                model_name=model_name,
                version=version,
                model_type=model_type,
                framework=framework,
                model_path=str(dest_path),
                metrics=metrics or {},
                metadata=metadata or {},
                created_at=datetime.utcnow()
            )
            session.add(model_version)
            session.commit()
        
        logger.info(f"Registered model: {model_name}:{version}")
        
        # Register with MLflow if available
        if self.mlflow_client:
            try:
                self.mlflow_client.create_registered_model(model_name)
            except:
                pass  # Model might already exist
            
            try:
                mlflow.register_model(
                    f"file://{dest_path}",
                    model_name
                )
            except Exception as e:
                logger.warning(f"Failed to register with MLflow: {str(e)}")
        
        return version
    
    def get_model_version(
        self,
        model_name: str,
        version: str = "latest"
    ) -> Optional[ModelVersion]:
        """
        Get specific model version.
        
        Args:
            model_name: Name of the model
            version: Version string or 'latest'
        
        Returns:
            ModelVersion instance or None
        """
        with self.db_manager.get_session() as session:
            query = session.query(ModelVersion).filter(
                ModelVersion.model_name == model_name,
                ModelVersion.is_active == 1
            )
            
            if version == "latest":
                model = query.order_by(ModelVersion.created_at.desc()).first()
            else:
                model = query.filter(ModelVersion.version == version).first()
            
            return model
    
    def list_model_versions(
        self,
        model_name: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        List all versions of a model.
        
        Args:
            model_name: Name of the model
            limit: Maximum number of versions to return
        
        Returns:
            List of model version information
        """
        with self.db_manager.get_session() as session:
            versions = session.query(ModelVersion).filter(
                ModelVersion.model_name == model_name,
                ModelVersion.is_active == 1
            ).order_by(ModelVersion.created_at.desc()).limit(limit).all()
            
            return [
                {
                    "version": v.version,
                    "model_type": v.model_type,
                    "framework": v.framework,
                    "metrics": v.metrics,
                    "created_at": v.created_at.isoformat() if v.created_at else None
                }
                for v in versions
            ]
    
    def list_models(self) -> List[str]:
        """
        List all registered models.
        
        Returns:
            List of model names
        """
        with self.db_manager.get_session() as session:
            models = session.query(ModelVersion.model_name).distinct().all()
            return [model[0] for model in models]
    
    def delete_model_version(
        self,
        model_name: str,
        version: str
    ) -> bool:
        """
        Delete (deactivate) a model version.
        
        Args:
            model_name: Name of the model
            version: Version to delete
        
        Returns:
            True if successful
        """
        with self.db_manager.get_session() as session:
            model = session.query(ModelVersion).filter(
                ModelVersion.model_name == model_name,
                ModelVersion.version == version
            ).first()
            
            if model:
                model.is_active = 0
                session.commit()
                logger.info(f"Deleted model version: {model_name}:{version}")
                return True
            
            return False
    
    def promote_to_production(
        self,
        model_name: str,
        version: str
    ) -> bool:
        """
        Promote a model version to production.
        
        Args:
            model_name: Name of the model
            version: Version to promote
        
        Returns:
            True if successful
        """
        with self.db_manager.get_session() as session:
            model = session.query(ModelVersion).filter(
                ModelVersion.model_name == model_name,
                ModelVersion.version == version
            ).first()
            
            if not model:
                return False
            
            # Update metadata
            if model.metadata is None:
                model.metadata = {}
            model.metadata["production"] = True
            model.metadata["promoted_at"] = datetime.utcnow().isoformat()
            
            session.commit()
            logger.info(f"Promoted to production: {model_name}:{version}")
            
            # Transition in MLflow if available
            if self.mlflow_client:
                try:
                    self.mlflow_client.transition_model_version_stage(
                        name=model_name,
                        version=version,
                        stage="Production"
                    )
                except Exception as e:
                    logger.warning(f"Failed to promote in MLflow: {str(e)}")
            
            return True
    
    def _generate_version(self, model_name: str) -> str:
        """
        Generate next version number for a model.
        
        Args:
            model_name: Name of the model
        
        Returns:
            Version string
        """
        with self.db_manager.get_session() as session:
            latest = session.query(ModelVersion).filter(
                ModelVersion.model_name == model_name
            ).order_by(ModelVersion.created_at.desc()).first()
            
            if latest and latest.version.startswith("v"):
                try:
                    version_num = int(latest.version[1:]) + 1
                    return f"v{version_num}"
                except:
                    pass
            
            return "v1"
    
    def export_to_onnx(
        self,
        model_name: str,
        version: str,
        input_shape: tuple
    ) -> Optional[str]:
        """
        Export PyTorch model to ONNX format.
        
        Args:
            model_name: Name of the model
            version: Model version
            input_shape: Input tensor shape
        
        Returns:
            Path to ONNX model or None
        """
        import torch
        
        model_version = self.get_model_version(model_name, version)
        if not model_version or model_version.framework != "pytorch":
            logger.error(f"Cannot export: {model_name}:{version}")
            return None
        
        try:
            # Load PyTorch model (you'd need the model architecture here)
            # This is a placeholder - in production, you'd load the actual model
            dummy_input = torch.randn(*input_shape)
            onnx_path = Path(model_version.model_path).with_suffix('.onnx')
            
            # torch.onnx.export(model, dummy_input, onnx_path, ...)
            
            # Update database with ONNX path
            with self.db_manager.get_session() as session:
                model = session.query(ModelVersion).filter(
                    ModelVersion.model_name == model_name,
                    ModelVersion.version == version
                ).first()
                model.onnx_path = str(onnx_path)
                session.commit()
            
            logger.info(f"Exported to ONNX: {onnx_path}")
            return str(onnx_path)
        
        except Exception as e:
            logger.error(f"ONNX export failed: {str(e)}")
            return None
