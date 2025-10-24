# 训推一体化平台部署指南

## 快速开始

### 1. 环境要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少 8GB 内存
- 至少 50GB 磁盘空间

### 2. 克隆项目

```bash
git clone <repository-url>
cd train_inference_platform
```

### 3. 配置环境变量

复制环境变量模板：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置必要的参数：

```env
# 数据库配置
DATABASE_URL=postgresql://admin:password123@postgres:5432/train_inference_platform
REDIS_URL=redis://redis:6379
RABBITMQ_URL=amqp://admin:password123@rabbitmq:5672

# 安全配置
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here

# 文件存储路径
MODEL_DIR=/app/models
VIDEO_DIR=/app/videos
LOG_DIR=/app/logs
```

### 4. 启动服务

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 5. 访问服务

- **Web界面**: http://localhost:3000
- **API文档**: http://localhost:8000/docs
- **Grafana监控**: http://localhost:3001 (admin/admin123)
- **Prometheus**: http://localhost:9090

## 服务说明

### 核心服务

1. **backend** (端口 8000)
   - 主API服务
   - 提供RESTful API接口
   - 管理训练和推理任务

2. **frontend** (端口 3000)
   - React Web界面
   - 用户交互界面
   - 实时监控面板

3. **training-service** (端口 8001)
   - 模型训练服务
   - 支持PyTorch、TensorFlow等框架
   - 分布式训练支持

4. **inference-service** (端口 8002)
   - 模型推理服务
   - 高性能推理引擎
   - 支持多种模型格式

5. **video-service** (端口 8003)
   - 视频流处理服务
   - GB28181协议支持
   - 实时视频分析

### 基础设施服务

1. **postgres** (端口 5432)
   - 主数据库
   - 存储任务和模型信息

2. **redis** (端口 6379)
   - 缓存服务
   - 任务队列

3. **rabbitmq** (端口 5672/15672)
   - 消息队列
   - 任务调度

4. **prometheus** (端口 9090)
   - 监控数据收集

5. **grafana** (端口 3001)
   - 监控面板

## 使用指南

### 1. 创建训练任务

通过Web界面或API创建训练任务：

```bash
curl -X POST "http://localhost:8000/api/v1/training/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ResNet50训练",
    "description": "图像分类模型训练",
    "model_type": "classification",
    "model_config": {
      "architecture": "ResNet50",
      "num_classes": 1000
    },
    "dataset_path": "/app/data/imagenet",
    "training_config": {
      "epochs": 100,
      "batch_size": 32,
      "learning_rate": 0.001
    }
  }'
```

### 2. 部署模型

```bash
curl -X POST "http://localhost:8000/api/v1/inference/models" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ResNet50",
    "version": "1.0.0",
    "model_type": "classification",
    "framework": "pytorch",
    "model_path": "/app/models/resnet50.pth",
    "input_shape": {"batch": 1, "channels": 3, "height": 224, "width": 224},
    "output_shape": {"batch": 1, "classes": 1000}
  }'
```

### 3. 创建推理任务

```bash
curl -X POST "http://localhost:8000/api/v1/inference/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "图像分类推理",
    "model_id": "model-id-here",
    "input_type": "image",
    "input_file_path": "/app/data/test_image.jpg",
    "batch_size": 1
  }'
```

### 4. 配置视频流

```bash
curl -X POST "http://localhost:8000/api/v1/video/streams" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Camera-01",
    "device_id": "34020000001320000001",
    "ip_address": "192.168.1.100",
    "port": 5060,
    "stream_type": "real_time"
  }'
```

## 监控和维护

### 1. 查看系统状态

```bash
# 查看所有容器状态
docker-compose ps

# 查看特定服务日志
docker-compose logs -f backend

# 查看资源使用情况
docker stats
```

### 2. 备份数据

```bash
# 备份数据库
docker-compose exec postgres pg_dump -U admin train_inference_platform > backup.sql

# 备份模型文件
tar -czf models_backup.tar.gz /app/models/
```

### 3. 更新服务

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose up -d --build
```

## 故障排除

### 常见问题

1. **服务启动失败**
   - 检查端口是否被占用
   - 查看服务日志：`docker-compose logs service-name`

2. **数据库连接失败**
   - 检查数据库服务是否正常启动
   - 验证连接字符串配置

3. **内存不足**
   - 增加Docker内存限制
   - 优化模型配置

4. **GPU不可用**
   - 安装NVIDIA Docker支持
   - 配置GPU资源

### 日志位置

- 应用日志：`/app/logs/`
- Docker日志：`docker-compose logs`
- 系统日志：`/var/log/`

## 性能优化

### 1. 资源配置

根据实际需求调整Docker Compose中的资源限制：

```yaml
services:
  training-service:
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4'
```

### 2. 数据库优化

- 调整PostgreSQL配置
- 创建适当的索引
- 定期清理历史数据

### 3. 缓存优化

- 配置Redis内存限制
- 设置合适的过期时间
- 使用Redis集群

## 安全建议

1. **更改默认密码**
2. **配置防火墙规则**
3. **启用HTTPS**
4. **定期更新依赖**
5. **备份重要数据**

## 扩展功能

### 1. 添加新的模型类型

在相应的服务中添加新的模型处理器。

### 2. 集成更多视频协议

扩展视频服务以支持更多协议。

### 3. 添加用户管理

集成认证和授权系统。

### 4. 实现分布式训练

配置多节点训练环境。