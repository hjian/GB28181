# 架构设计文档 (Architecture Design)

## 系统概述

ML训推一体化平台是一个生产级的机器学习平台，提供从模型训练到推理部署的完整生命周期管理。

## 核心设计原则

1. **微服务架构**: 训练、推理、模型管理解耦，独立扩展
2. **高可用性**: 无状态设计，支持水平扩展
3. **可观测性**: 完整的日志、监控和追踪
4. **性能优化**: 模型缓存、批处理、异步处理
5. **安全性**: API认证、数据加密、权限控制

## 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         客户端层                                  │
│              (Web UI / CLI / SDK / Third-party Apps)            │
└─────────────────┬───────────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────────┐
│                      API Gateway (FastAPI)                      │
│  ┌──────────────┬──────────────┬──────────────┬───────────────┐ │
│  │ 认证/授权     │ 限流/熔断     │ 路由/负载均衡  │ API 版本管理   │ │
│  └──────────────┴──────────────┴──────────────┴───────────────┘ │
└─────────────────┬───────────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┬──────────────┐
    │             │             │              │
┌───▼────┐  ┌────▼─────┐  ┌────▼──────┐  ┌───▼──────┐
│Training│  │Inference │  │  Model    │  │Monitor   │
│Service │  │ Service  │  │Management │  │Service   │
└───┬────┘  └────┬─────┘  └────┬──────┘  └───┬──────┘
    │            │             │              │
┌───▼────────────▼─────────────▼──────────────▼──────┐
│              数据层 / 存储层                         │
│  ┌─────────┬─────────┬──────────┬──────────────┐   │
│  │PostgreSQL│  Redis  │  MinIO   │   MLflow     │   │
│  │ (元数据) │ (缓存)   │ (模型存储)│ (实验追踪)    │   │
│  └─────────┴─────────┴──────────┴──────────────┘   │
└────────────────────────────────────────────────────┘
```

## 核心组件详解

### 1. API Gateway (API 网关)

**职责**:
- 统一入口，路由请求到各个服务
- 认证和授权
- 请求限流和熔断
- API 版本管理
- 请求/响应日志

**技术栈**:
- FastAPI: 高性能异步Web框架
- Pydantic: 数据验证
- CORS: 跨域支持

**关键文件**:
- `ml_platform/api_gateway/main.py`

### 2. Training Service (训练服务)

**职责**:
- 管理训练任务生命周期
- 分布式训练支持
- 超参数管理
- 实验追踪
- 模型检查点管理

**技术栈**:
- PyTorch: 深度学习框架
- MLflow: 实验追踪
- Distributed Data Parallel: 分布式训练

**工作流程**:
```
1. 接收训练请求 → 创建 Job
2. 验证配置 → 加载数据
3. 初始化模型 → 开始训练
4. 记录指标 → 保存检查点
5. 注册模型 → 更新 Job 状态
```

**关键文件**:
- `ml_platform/training/service.py`

### 3. Inference Service (推理服务)

**职责**:
- 模型加载和缓存
- 批量推理
- 动态批处理
- 模型优化 (ONNX/TensorRT)
- 性能监控

**技术栈**:
- ONNX Runtime: 推理引擎
- TensorRT: GPU加速 (可选)
- Model Cache: LRU缓存策略

**优化策略**:
```
1. 模型缓存: LRU策略，减少模型加载时间
2. 动态批处理: 自动合并请求，提高吞吐量
3. 模型优化: ONNX转换，FP16/INT8量化
4. 异步处理: 非阻塞I/O
```

**关键文件**:
- `ml_platform/inference/service.py`

### 4. Model Management (模型管理)

**职责**:
- 模型版本控制
- 模型注册和发布
- A/B测试支持
- 模型回滚
- 元数据管理

**技术栈**:
- MLflow Model Registry
- MinIO: 模型文件存储
- PostgreSQL: 版本元数据

**版本管理流程**:
```
1. 训练完成 → 注册新版本
2. 验证模型 → 添加元数据
3. 测试部署 → A/B测试
4. 验证通过 → 提升到生产
5. 监控性能 → 必要时回滚
```

**关键文件**:
- `ml_platform/model_management/registry.py`

## 数据流

### 训练流程

```
用户提交训练请求
    ↓
API Gateway 验证请求
    ↓
Training Service 创建 Job
    ↓
加载数据集和配置
    ↓
开始训练循环
    ├→ 记录 Metrics (MLflow)
    ├→ 保存 Checkpoint (MinIO)
    └→ 更新 Job 状态 (PostgreSQL)
    ↓
训练完成
    ↓
注册模型到 Model Registry
    ↓
返回结果给用户
```

### 推理流程

```
用户发送推理请求
    ↓
API Gateway 路由请求
    ↓
Inference Service 接收
    ↓
检查模型缓存
    ├→ 命中: 直接使用
    └→ 未命中: 加载模型
    ↓
预处理输入数据
    ↓
执行推理 (ONNX Runtime)
    ↓
后处理输出结果
    ↓
记录日志 (PostgreSQL)
    ↓
返回预测结果
```

## 数据库设计

### TrainingJob 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| job_id | String | 唯一Job ID |
| model_type | String | 模型类型 |
| dataset | String | 数据集 |
| status | Enum | 状态 |
| hyperparameters | JSON | 超参数 |
| metrics | JSON | 训练指标 |
| model_path | String | 模型路径 |
| created_at | DateTime | 创建时间 |
| started_at | DateTime | 开始时间 |
| completed_at | DateTime | 完成时间 |
| error_message | String | 错误信息 |

### ModelVersion 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| model_name | String | 模型名称 |
| version | String | 版本号 |
| model_type | String | 模型类型 |
| framework | String | 框架 |
| model_path | String | 模型路径 |
| onnx_path | String | ONNX路径 |
| metrics | JSON | 性能指标 |
| metadata | JSON | 元数据 |
| is_active | Integer | 是否激活 |
| created_at | DateTime | 创建时间 |
| created_by | String | 创建者 |

### InferenceLog 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| request_id | String | 请求ID |
| model_name | String | 模型名称 |
| model_version | String | 模型版本 |
| latency_ms | Float | 延迟(毫秒) |
| batch_size | Integer | 批大小 |
| input_shape | String | 输入形状 |
| created_at | DateTime | 时间戳 |
| status | String | 状态 |
| error_message | String | 错误信息 |

## 配置管理

配置文件采用分层设计：

```yaml
config/config.yaml           # 主配置
├── api_gateway              # API网关配置
├── training                 # 训练配置
│   ├── gpus                # GPU设备
│   ├── distributed         # 分布式设置
│   └── defaults           # 默认超参数
├── inference                # 推理配置
│   ├── optimization        # 优化设置
│   └── batch_size         # 批大小
├── model_management         # 模型管理配置
│   ├── mlflow             # MLflow设置
│   └── storage            # 存储设置
└── monitoring              # 监控配置
```

## 监控和可观测性

### 指标收集

使用 Prometheus 收集以下指标：

**训练指标**:
- 训练任务数量（按状态）
- 平均训练时间
- GPU利用率
- 内存使用率

**推理指标**:
- 请求QPS
- 平均延迟
- P95/P99延迟
- 成功率/错误率
- 模型缓存命中率

### 日志管理

采用结构化日志（JSON格式）：

```json
{
  "timestamp": "2024-10-24T10:30:00Z",
  "level": "INFO",
  "service": "inference_service",
  "request_id": "abc123",
  "message": "Prediction completed",
  "latency_ms": 15.2,
  "model_name": "resnet50",
  "model_version": "v1"
}
```

### 链路追踪

使用请求ID跟踪完整调用链：

```
Request ID: abc123
├─ API Gateway (2ms)
├─ Inference Service (15ms)
│  ├─ Model Load (5ms)
│  ├─ Preprocessing (2ms)
│  ├─ Inference (6ms)
│  └─ Postprocessing (2ms)
└─ Database Log (1ms)
```

## 性能优化

### 1. 模型推理优化

- **ONNX转换**: 减少框架开销
- **量化**: FP16/INT8精度
- **批处理**: 动态批处理
- **模型缓存**: LRU缓存策略
- **异步I/O**: 非阻塞请求处理

### 2. 训练优化

- **分布式训练**: 多GPU并行
- **混合精度**: AMP自动混合精度
- **梯度累积**: 大批次训练
- **数据加载**: 多进程DataLoader

### 3. 数据库优化

- **连接池**: 复用数据库连接
- **索引**: 关键字段建索引
- **批量操作**: 减少往返次数
- **读写分离**: 主从架构

## 安全性

### 1. 认证和授权

- API Key认证
- JWT Token
- 基于角色的访问控制(RBAC)

### 2. 数据安全

- 传输加密(TLS/HTTPS)
- 敏感数据加密存储
- 数据脱敏

### 3. 网络安全

- 防火墙规则
- DDoS防护
- 请求限流

## 扩展性

### 水平扩展

所有服务都是无状态的，支持水平扩展：

```bash
# 扩展API Gateway
docker-compose up -d --scale api-gateway=3

# 使用Kubernetes
kubectl scale deployment api-gateway --replicas=5
```

### 负载均衡

- API Gateway: Nginx/HAProxy
- Inference: 轮询/最少连接
- Training: 任务队列分发

## 部署架构

### Docker Compose (开发/测试)

```
单机部署
├── 所有服务在一台机器
├── 数据卷持久化
└── 适合开发和小规模测试
```

### Kubernetes (生产)

```
集群部署
├── 多节点分布式
├── 自动伸缩
├── 高可用性
├── 滚动更新
└── 服务发现
```

## 最佳实践

1. **版本管理**: 所有模型都要版本化
2. **实验追踪**: 记录所有训练超参数和指标
3. **监控告警**: 设置关键指标告警
4. **灰度发布**: 新模型先小流量测试
5. **备份恢复**: 定期备份模型和数据
6. **文档维护**: 及时更新API文档

## 未来扩展

- [ ] AutoML 自动机器学习
- [ ] 联邦学习支持
- [ ] 模型蒸馏和压缩
- [ ] 边缘推理部署
- [ ] 流式推理
- [ ] 多租户支持
- [ ] WebAssembly推理
- [ ] GraphQL API

## 技术选型理由

| 组件 | 选型 | 理由 |
|------|------|------|
| Web框架 | FastAPI | 高性能、异步、自动文档 |
| 深度学习 | PyTorch | 灵活、生态完善、易用 |
| 推理引擎 | ONNX Runtime | 跨平台、高性能、优化好 |
| 数据库 | PostgreSQL | 可靠、功能强大、JSON支持 |
| 缓存 | Redis | 快速、简单、支持多种数据结构 |
| 对象存储 | MinIO | S3兼容、自部署、开源 |
| 实验追踪 | MLflow | 标准化、集成好、功能完整 |
| 监控 | Prometheus+Grafana | 业界标准、生态完善 |
| 容器编排 | Docker+K8s | 标准化、成熟、社区活跃 |

## 总结

本平台提供了一个完整的、生产级的ML训推一体化解决方案，具有以下特点：

✓ **完整性**: 覆盖训练到推理全流程
✓ **高性能**: 多级优化，毫秒级延迟
✓ **可扩展**: 微服务架构，水平扩展
✓ **易用性**: RESTful API，清晰文档
✓ **可观测**: 完整监控和日志
✓ **生产就绪**: 高可用、容错、安全

适用于从原型验证到大规模生产部署的各个阶段。
