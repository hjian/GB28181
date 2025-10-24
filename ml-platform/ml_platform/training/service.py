"""Training service for ML Platform."""

import os
import uuid
import torch
import torch.nn as nn
import torch.optim as optim
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from torch.utils.data import DataLoader
import mlflow
import mlflow.pytorch

from ..common.logger import setup_logger
from ..common.database import DatabaseManager, TrainingJob, JobStatus


logger = setup_logger("training_service")


class TrainingService:
    """Service for managing training jobs."""
    
    def __init__(
        self,
        db_manager: DatabaseManager,
        checkpoint_dir: str,
        mlflow_tracking_uri: Optional[str] = None
    ):
        """
        Initialize training service.
        
        Args:
            db_manager: Database manager instance
            checkpoint_dir: Directory for saving checkpoints
            mlflow_tracking_uri: MLflow tracking server URI
        """
        self.db_manager = db_manager
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        if mlflow_tracking_uri:
            mlflow.set_tracking_uri(mlflow_tracking_uri)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Training service initialized with device: {self.device}")
    
    def create_training_job(
        self,
        model_type: str,
        dataset: str,
        hyperparameters: Dict[str, Any]
    ) -> str:
        """
        Create a new training job.
        
        Args:
            model_type: Type of model to train
            dataset: Dataset identifier
            hyperparameters: Training hyperparameters
        
        Returns:
            Job ID
        """
        job_id = str(uuid.uuid4())
        
        with self.db_manager.get_session() as session:
            job = TrainingJob(
                job_id=job_id,
                model_type=model_type,
                dataset=dataset,
                status=JobStatus.PENDING,
                hyperparameters=hyperparameters
            )
            session.add(job)
            session.commit()
        
        logger.info(f"Created training job: {job_id}")
        return job_id
    
    def run_training(
        self,
        job_id: str,
        model: nn.Module,
        train_loader: DataLoader,
        val_loader: Optional[DataLoader] = None
    ) -> Dict[str, Any]:
        """
        Execute training for a job.
        
        Args:
            job_id: Training job ID
            model: PyTorch model to train
            train_loader: Training data loader
            val_loader: Validation data loader
        
        Returns:
            Training results and metrics
        """
        with self.db_manager.get_session() as session:
            job = session.query(TrainingJob).filter_by(job_id=job_id).first()
            if not job:
                raise ValueError(f"Job not found: {job_id}")
            
            job.status = JobStatus.RUNNING
            job.started_at = datetime.utcnow()
            session.commit()
        
        try:
            # Start MLflow run
            with mlflow.start_run(run_name=f"job_{job_id}"):
                mlflow.log_params(job.hyperparameters)
                
                # Training setup
                model = model.to(self.device)
                criterion = nn.CrossEntropyLoss()
                
                optimizer_name = job.hyperparameters.get("optimizer", "adam").lower()
                lr = job.hyperparameters.get("learning_rate", 0.001)
                
                if optimizer_name == "adam":
                    optimizer = optim.Adam(model.parameters(), lr=lr)
                elif optimizer_name == "sgd":
                    optimizer = optim.SGD(model.parameters(), lr=lr, momentum=0.9)
                else:
                    optimizer = optim.Adam(model.parameters(), lr=lr)
                
                epochs = job.hyperparameters.get("epochs", 10)
                
                # Training loop
                best_val_loss = float('inf')
                metrics = {}
                
                for epoch in range(epochs):
                    # Train
                    model.train()
                    train_loss = 0.0
                    train_correct = 0
                    train_total = 0
                    
                    for batch_idx, (data, target) in enumerate(train_loader):
                        data, target = data.to(self.device), target.to(self.device)
                        
                        optimizer.zero_grad()
                        output = model(data)
                        loss = criterion(output, target)
                        loss.backward()
                        optimizer.step()
                        
                        train_loss += loss.item()
                        _, predicted = output.max(1)
                        train_total += target.size(0)
                        train_correct += predicted.eq(target).sum().item()
                    
                    train_loss /= len(train_loader)
                    train_acc = 100. * train_correct / train_total
                    
                    # Validate
                    val_loss, val_acc = 0.0, 0.0
                    if val_loader:
                        val_loss, val_acc = self._validate(model, val_loader, criterion)
                    
                    # Log metrics
                    mlflow.log_metrics({
                        "train_loss": train_loss,
                        "train_acc": train_acc,
                        "val_loss": val_loss,
                        "val_acc": val_acc
                    }, step=epoch)
                    
                    logger.info(
                        f"Epoch {epoch+1}/{epochs} - "
                        f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}% - "
                        f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%"
                    )
                    
                    # Save best model
                    if val_loader and val_loss < best_val_loss:
                        best_val_loss = val_loss
                        model_path = self.checkpoint_dir / f"{job_id}_best.pth"
                        torch.save(model.state_dict(), model_path)
                        mlflow.pytorch.log_model(model, "model")
                
                metrics = {
                    "final_train_loss": train_loss,
                    "final_train_acc": train_acc,
                    "best_val_loss": best_val_loss,
                    "final_val_acc": val_acc
                }
                
                # Update job status
                with self.db_manager.get_session() as session:
                    job = session.query(TrainingJob).filter_by(job_id=job_id).first()
                    job.status = JobStatus.COMPLETED
                    job.completed_at = datetime.utcnow()
                    job.metrics = metrics
                    job.model_path = str(model_path)
                    session.commit()
                
                logger.info(f"Training job {job_id} completed successfully")
                return metrics
        
        except Exception as e:
            logger.error(f"Training job {job_id} failed: {str(e)}")
            
            with self.db_manager.get_session() as session:
                job = session.query(TrainingJob).filter_by(job_id=job_id).first()
                job.status = JobStatus.FAILED
                job.completed_at = datetime.utcnow()
                job.error_message = str(e)
                session.commit()
            
            raise
    
    def _validate(
        self,
        model: nn.Module,
        val_loader: DataLoader,
        criterion: nn.Module
    ) -> tuple[float, float]:
        """
        Validate model.
        
        Args:
            model: PyTorch model
            val_loader: Validation data loader
            criterion: Loss function
        
        Returns:
            Tuple of (validation loss, validation accuracy)
        """
        model.eval()
        val_loss = 0.0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for data, target in val_loader:
                data, target = data.to(self.device), target.to(self.device)
                output = model(data)
                loss = criterion(output, target)
                
                val_loss += loss.item()
                _, predicted = output.max(1)
                total += target.size(0)
                correct += predicted.eq(target).sum().item()
        
        val_loss /= len(val_loader)
        val_acc = 100. * correct / total
        
        return val_loss, val_acc
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get training job status.
        
        Args:
            job_id: Job ID
        
        Returns:
            Job status information
        """
        with self.db_manager.get_session() as session:
            job = session.query(TrainingJob).filter_by(job_id=job_id).first()
            if not job:
                raise ValueError(f"Job not found: {job_id}")
            
            return {
                "job_id": job.job_id,
                "model_type": job.model_type,
                "status": job.status.value,
                "metrics": job.metrics,
                "created_at": job.created_at.isoformat() if job.created_at else None,
                "started_at": job.started_at.isoformat() if job.started_at else None,
                "completed_at": job.completed_at.isoformat() if job.completed_at else None,
                "error_message": job.error_message
            }
