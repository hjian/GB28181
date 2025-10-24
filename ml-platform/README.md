# 训推一体化机器学习平台

一个生产级的集成训练和推理的机器学习平台，支持模型全生命周期管理。

## 核心功能

- 🚀 **分布式训练**: 支持多GPU训练和分布式训练
- 🎯 **高性能推理**: 基于ONNX/TensorRT的优化推理引擎
- 📦 **模型版本管理**: 完整的模型版本控制和回滚
- 🔄 **热更新**: 支持模型在线更新，无需停机
- 📊 **监控可视化**: 实时监控训练和推理性能
- 🔌 **RESTful API**: 统一的API接口
- 🐳 **容器化部署**: Docker/Kubernetes支持

## 架构设计

```
┌─────────────────────────────────────────────────────┐
│                    API Gateway                      │
│          (FastAPI + Load Balancer)                  │
└──────────────┬──────────────────┬───────────────────┘
               │                  │
       ┌───────▼────────┐  ┌─────▼──────────┐
       │ Training Service│  │Inference Service│
       │   (PyTorch)     │  │  (ONNX/Triton)  │
       └────────┬────────┘  └────────┬────────┘
                │                    │
        ┌───────▼────────────────────▼────────┐
        │      Model Management Service       │
        │   (MLflow + Model Registry)         │
        └──────────────┬──────────────────────┘
                       │
        ┌──────────────▼──────────────────────┐
        │   Storage (MinIO/S3) + Database     │
        └─────────────────────────────────────┘
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动服务

```bash
# 启动所有服务
docker-compose up -d

# 或手动启动各个服务
python -m ml_platform.api_gateway.main
python -m ml_platform.training.service
python -m ml_platform.inference.service
```

### 使用示例

#### 1. 训练模型

```python
import requests

response = requests.post('http://localhost:8000/api/v1/training/jobs', json={
    "model_type": "resnet50",
    "dataset": "imagenet",
    "hyperparameters": {
        "batch_size": 32,
        "learning_rate": 0.001,
        "epochs": 10
    }
})
job_id = response.json()['job_id']
```

#### 2. 模型推理

```python
import requests

response = requests.post('http://localhost:8000/api/v1/inference/predict', 
    files={'image': open('test.jpg', 'rb')},
    data={'model_name': 'resnet50', 'version': 'latest'}
)
predictions = response.json()['predictions']
```

## 项目结构

```
ml-platform/
├── api_gateway/          # API网关
├── training/             # 训练服务
├── inference/            # 推理服务
├── model_management/     # 模型管理
├── common/               # 公共组件
├── config/               # 配置文件
├── tests/                # 测试
└── deployment/           # 部署配置
```

## 配置

编辑 `config/config.yaml` 文件配置平台参数：

```yaml
training:
  gpus: [0, 1, 2, 3]
  distributed: true
  
inference:
  batch_size: 8
  workers: 4
  
model_registry:
  backend: "mlflow"
  tracking_uri: "http://localhost:5000"
```

## 监控

访问监控面板：
- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090
- MLflow UI: http://localhost:5000

## License

MIT License
