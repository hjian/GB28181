# 训推一体化平台

## 项目概述

基于GB28181视频监控系统的训推一体化平台，集成了模型训练、推理部署、视频流处理等功能。

## 功能特性

- 🎯 **模型训练**: 支持多种深度学习框架的训练任务管理
- 🚀 **模型推理**: 高性能的模型推理服务
- 📹 **视频处理**: 集成GB28181视频流处理
- 🌐 **Web界面**: 直观的管理和监控界面
- 📊 **监控告警**: 完整的系统监控和日志管理
- 🐳 **容器化**: 支持Docker容器化部署

## 技术栈

- **后端**: Python FastAPI, C++ (GB28181)
- **前端**: React + TypeScript
- **数据库**: PostgreSQL, Redis
- **消息队列**: RabbitMQ
- **容器化**: Docker, Docker Compose
- **监控**: Prometheus, Grafana
- **ML框架**: PyTorch, TensorFlow, ONNX

## 项目结构

```
train_inference_platform/
├── backend/                 # 后端服务
│   ├── api/                # API接口
│   ├── core/               # 核心业务逻辑
│   ├── models/             # 数据模型
│   ├── services/           # 业务服务
│   └── utils/              # 工具函数
├── frontend/               # 前端界面
│   ├── src/
│   │   ├── components/     # 组件
│   │   ├── pages/          # 页面
│   │   ├── services/       # API服务
│   │   └── utils/          # 工具函数
│   └── public/
├── ml_services/            # ML服务
│   ├── training/           # 训练服务
│   ├── inference/          # 推理服务
│   └── models/             # 模型管理
├── video_services/         # 视频服务
│   ├── gb28181/           # GB28181协议处理
│   ├── stream/            # 视频流处理
│   └── storage/           # 视频存储
├── infrastructure/         # 基础设施
│   ├── docker/            # Docker配置
│   ├── k8s/               # Kubernetes配置
│   └── monitoring/        # 监控配置
└── docs/                  # 文档
```

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- Docker & Docker Compose
- PostgreSQL 12+
- Redis 6+

### 安装部署

1. 克隆项目
```bash
git clone <repository-url>
cd train_inference_platform
```

2. 启动服务
```bash
docker-compose up -d
```

3. 访问Web界面
```
http://localhost:3000
```

## 开发指南

详细的开发指南请参考 [docs/development.md](docs/development.md)

## 许可证

MIT License