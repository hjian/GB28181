"""Configuration management for ML Platform."""

import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class APIGatewayConfig(BaseModel):
    """API Gateway configuration."""
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    log_level: str = "info"
    cors_origins: list[str] = []


class TrainingConfig(BaseModel):
    """Training service configuration."""
    gpus: list[int] = [0]
    distributed: bool = False
    backend: str = "nccl"
    max_concurrent_jobs: int = 4
    checkpoint_dir: str = "/data/checkpoints"
    log_dir: str = "/data/logs/training"
    defaults: Dict[str, Any] = Field(default_factory=dict)


class InferenceConfig(BaseModel):
    """Inference service configuration."""
    host: str = "0.0.0.0"
    port: int = 8001
    workers: int = 4
    batch_size: int = 8
    max_batch_delay_ms: int = 50
    model_cache_size: int = 5
    device: str = "cuda"
    optimization: Dict[str, Any] = Field(default_factory=dict)


class ModelManagementConfig(BaseModel):
    """Model management configuration."""
    registry_type: str = "mlflow"
    mlflow: Dict[str, str] = Field(default_factory=dict)
    storage: Dict[str, Any] = Field(default_factory=dict)
    versioning: Dict[str, Any] = Field(default_factory=dict)


class DatabaseConfig(BaseModel):
    """Database configuration."""
    type: str = "postgresql"
    host: str = "localhost"
    port: int = 5432
    database: str = "ml_platform"
    username: str = "postgres"
    password: str = "postgres"
    pool_size: int = 10

    @property
    def url(self) -> str:
        """Generate database URL."""
        return f"{self.type}://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


class RedisConfig(BaseModel):
    """Redis configuration."""
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None
    max_connections: int = 50


class Config(BaseSettings):
    """Main configuration class."""
    api_gateway: APIGatewayConfig = Field(default_factory=APIGatewayConfig)
    training: TrainingConfig = Field(default_factory=TrainingConfig)
    inference: InferenceConfig = Field(default_factory=InferenceConfig)
    model_management: ModelManagementConfig = Field(default_factory=ModelManagementConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"

    @classmethod
    def from_yaml(cls, config_path: str) -> "Config":
        """Load configuration from YAML file."""
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(path, "r") as f:
            config_dict = yaml.safe_load(f)
        
        return cls(**config_dict)


# Global configuration instance
_config: Optional[Config] = None


def get_config(config_path: Optional[str] = None) -> Config:
    """Get or initialize global configuration."""
    global _config
    
    if _config is None:
        if config_path is None:
            config_path = "config/config.yaml"
        _config = Config.from_yaml(config_path)
    
    return _config


def reload_config(config_path: str) -> Config:
    """Reload configuration from file."""
    global _config
    _config = Config.from_yaml(config_path)
    return _config
