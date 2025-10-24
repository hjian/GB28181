# 快速开始指南 (Quick Start Guide)

本指南将帮助您在10分钟内启动并运行ML训推一体化平台。

## 前置要求

- Docker 和 Docker Compose
- Python 3.8+
- NVIDIA GPU (推理优化，可选)
- 至少 8GB RAM

## 步骤 1: 克隆项目

```bash
git clone <your-repo-url>
cd ml-platform
```

## 步骤 2: 启动服务

使用 Docker Compose 一键启动所有服务：

```bash
docker-compose up -d
```

这将启动以下服务：
- **PostgreSQL** (端口 5432): 数据库
- **Redis** (端口 6379): 缓存
- **MinIO** (端口 9000, 9001): 对象存储
- **MLflow** (端口 5000): 模型跟踪
- **API Gateway** (端口 8000): 主API服务
- **Prometheus** (端口 9090): 监控
- **Grafana** (端口 3000): 可视化

## 步骤 3: 验证服务状态

检查所有服务是否正常运行：

```bash
# 检查服务状态
docker-compose ps

# 测试 API Gateway
curl http://localhost:8000/health
```

预期响应：
```json
{"status": "healthy", "service": "ml-platform"}
```

## 步骤 4: 运行训练任务

使用提供的示例脚本创建训练任务：

```bash
# 安装 Python 依赖（本地测试）
pip install requests numpy

# 运行训练示例
python examples/train_example.py
```

或通过 API 直接调用：

```bash
curl -X POST http://localhost:8000/api/v1/training/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "model_type": "resnet50",
    "dataset": "imagenet",
    "hyperparameters": {
      "batch_size": 32,
      "learning_rate": 0.001,
      "epochs": 10
    }
  }'
```

## 步骤 5: 运行推理

训练完成后，进行模型推理：

```bash
# 运行推理示例
python examples/inference_example.py
```

或通过 API：

```bash
curl -X POST http://localhost:8000/api/v1/inference/predict \
  -H "Content-Type: application/json" \
  -d '{
    "model_name": "resnet50",
    "model_version": "latest",
    "input_data": [[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]]
  }'
```

## 步骤 6: 模型管理

查看和管理已注册的模型：

```bash
# 列出所有模型
curl http://localhost:8000/api/v1/models

# 查看模型版本
curl http://localhost:8000/api/v1/models/resnet50/versions

# 提升模型到生产环境
curl -X POST http://localhost:8000/api/v1/models/resnet50/versions/v1/promote
```

## 步骤 7: 访问监控面板

### MLflow UI
打开浏览器访问: http://localhost:5000
- 查看训练实验
- 比较模型性能
- 管理模型版本

### MinIO Console
打开浏览器访问: http://localhost:9001
- 用户名: `minioadmin`
- 密码: `minioadmin`
- 查看模型文件存储

### Grafana Dashboard
打开浏览器访问: http://localhost:3000
- 用户名: `admin`
- 密码: `admin`
- 查看性能指标和监控

### Prometheus
打开浏览器访问: http://localhost:9090
- 查看原始指标数据

## 完整 API 文档

启动服务后，访问交互式 API 文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 常见任务

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f api-gateway
docker-compose logs -f mlflow
```

### 停止服务

```bash
docker-compose down
```

### 停止并清理数据

```bash
docker-compose down -v
```

### 重启服务

```bash
docker-compose restart api-gateway
```

## 本地开发模式

如果想在本地开发而不使用 Docker：

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动基础设施服务
docker-compose up -d postgres redis minio mlflow

# 3. 设置环境变量
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/ml_platform"
export REDIS_HOST="localhost"
export MLFLOW_TRACKING_URI="http://localhost:5000"

# 4. 初始化数据库
python -c "from ml_platform.common.database import get_db_manager; \
           from ml_platform.common.config import get_config; \
           config = get_config(); \
           db = get_db_manager(config.database.url); \
           db.create_tables()"

# 5. 启动 API Gateway
python -m ml_platform.api_gateway.main
```

## 故障排除

### 端口冲突

如果端口已被占用，修改 `docker-compose.yml` 中的端口映射。

### 数据库连接失败

确保 PostgreSQL 服务已启动：
```bash
docker-compose ps postgres
docker-compose logs postgres
```

### GPU 不可用

如果没有 GPU，修改 `config/config.yaml`：
```yaml
inference:
  device: "cpu"
```

### 内存不足

减少并发工作进程数：
```yaml
api_gateway:
  workers: 2
```

## 下一步

- 阅读完整文档：[README.md](README.md)
- 学习架构设计：查看代码注释
- 自定义配置：编辑 `config/config.yaml`
- 添加自定义模型：实现自己的训练逻辑
- 部署到生产：参考 Kubernetes 部署示例

## 获取帮助

如有问题，请：
1. 查看日志：`docker-compose logs -f`
2. 检查服务健康：`curl http://localhost:8000/health`
3. 查看 API 文档：http://localhost:8000/docs
4. 提交 Issue

祝您使用愉快！🚀
