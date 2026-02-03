# CodeArts CLI 示例配置

本目录包含 CodeArts CLI 的示例配置文件，帮助您快速上手。

## 文件说明

### example_pipeline.json

流水线配置示例，包含以下内容：
- 构建阶段（compile）
- 测试阶段（unit-tests, integration-tests）
- 部署阶段（deploy-staging, deploy-production）
- 触发器配置（webhook, schedule, manual）
- 缓存配置
- 环境变量

使用方法：

```bash
codearts pipeline create \
  --project-id <project_id> \
  --name "My Pipeline" \
  --config examples/example_pipeline.json
```

### example_deployment.json

部署配置示例，包含以下内容：
- 部署策略（rolling）
- 资源限制和请求
- 健康检查配置
- 环境变量和密钥
- 存储卷配置
- 网络配置
- 自动扩缩容配置

使用方法：

```bash
codearts deploy create \
  --project-id <project_id> \
  --environment production \
  --version 1.0.0 \
  --config examples/example_deployment.json
```

## 自定义配置

您可以根据实际需求修改这些示例文件：

1. 复制示例文件：
```bash
cp examples/example_pipeline.json my_pipeline.json
```

2. 编辑配置文件：
```bash
vim my_pipeline.json
```

3. 使用自定义配置：
```bash
codearts pipeline create \
  --project-id <project_id> \
  --name "My Pipeline" \
  --config my_pipeline.json
```

## 配置模板

### 简单流水线模板

```json
{
  "version": "1.0",
  "name": "Simple Pipeline",
  "stages": [
    {
      "name": "build",
      "jobs": [
        {
          "name": "build",
          "image": "python:3.11",
          "script": [
            "pip install -r requirements.txt",
            "python setup.py build"
          ]
        }
      ]
    }
  ]
}
```

### 多阶段部署模板

```json
{
  "version": "1.0",
  "environment": "production",
  "strategy": "blue-green",
  "replicas": 2,
  "health_check": {
    "path": "/health",
    "port": 8080
  }
}
```

## 更多示例

如需更多示例，请访问：
- 官方文档：https://codearts.example.com/docs/examples
- 社区示例：https://codearts.example.com/community/examples
