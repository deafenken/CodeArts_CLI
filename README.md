# CodeArts CLI

CodeArts CLI 是一个功能强大的命令行工具，用于与 CodeArts 平台进行交互。它提供了一套完整的命令来管理项目、流水线、仓库、构建、部署和环境等资源。

## 功能特性

- 项目管理 - 创建、查看、更新和删除项目
- 流水线管理 - 管理和运行 CI/CD 流水线
- 仓库管理 - 管理代码仓库
- 构建管理 - 触发和监控构建任务
- 部署管理 - 管理应用部署
- 环境管理 - 管理不同环境配置
- AI Agent 集成 - 使用智能体进行项目开发

## 安装

```bash
# 从源码安装
pip install -e .

# 或使用 pip 安装
pip install codearts-cli
```

## 快速开始

### 1. 初始化配置

```bash
codearts config init
```

### 2. 登录认证

```bash
codearts login --api-key YOUR_API_KEY --api-secret YOUR_API_SECRET
```

### 3. 查看项目

```bash
codearts project list
```

## 主要命令

### 项目管理

```bash
# 列出项目
codearts project list

# 创建项目
codearts project create --name "My Project" --visibility private

# 获取项目详情
codearts project get <project_id>

# 更新项目
codearts project update <project_id> --name "New Name"

# 删除项目
codearts project delete <project_id> --force
```

### 流水线管理

```bash
# 列出流水线
codearts pipeline list --project-id <project_id>

# 创建流水线
codearts pipeline create --project-id <project_id> --name "My Pipeline"

# 运行流水线
codearts pipeline run <pipeline_id>

# 查看运行记录
codearts pipeline runs --pipeline-id <pipeline_id>
```

### 仓库管理

```bash
# 列出仓库
codearts repo list --project-id <project_id>

# 创建仓库
codearts repo create --project-id <project_id> --name "my-repo"
```

### 构建管理

```bash
# 列出构建
codearts build list --project-id <project_id>

# 触发构建
codearts build trigger --project-id <project_id> --branch main

# 查看构建日志
codearts build logs <build_id>
```

### 部署管理

```bash
# 列出部署
codearts deploy list --project-id <project_id>

# 创建部署
codearts deploy create --project-id <project_id> --environment production

# 查看部署状态
codearts deploy status <deployment_id>
```

### 环境管理

```bash
# 列出环境
codearts environment list --project-id <project_id>

# 创建环境
codearts environment create --project-id <project_id> --name staging
```

### AI Agent 功能

```bash
# 初始化 AI Agent
codearts agent init --api-key YOUR_AGENT_API_KEY

# 生成代码
codearts workflow create-file --file "src/main.py" --description "Main application"

# 代码审查
codearts agent review --file "src/main.py" --type security

# 交互式对话
codearts workflow chat --message "How can I optimize database queries?"
```

详细 AI Agent 使用指南请查看 [AGENT_GUIDE.md](AGENT_GUIDE.md)

## 配置管理

```bash
# 查看配置
codearts config show

# 设置配置项
codearts config set --key timeout --value 60

# 清除配置
codearts config clear
```

## 输出格式

所有命令支持多种输出格式：

```bash
codearts project list --output json    # JSON 格式
codearts project list --output yaml    # YAML 格式
codearts project list --output table   # 表格格式
```

## 配置文件

配置文件位置：
- Linux/macOS: `~/.codearts/config.json`
- Windows: `%USERPROFILE%\.codearts\config.json`

示例配置：

```json
{
  "api_endpoint": "https://api.codearts.example.com",
  "api_key": null,
  "api_secret": null,
  "timeout": 30,
  "verify_ssl": true,
  "output_format": "json",
  "log_level": "INFO"
}
```

## 环境变量

```bash
export CODEARTS_API_KEY="your_api_key"
export CODEARTS_API_SECRET="your_api_secret"
export CODEARTS_API_ENDPOINT="https://api.codearts.example.com"
```

## 开发

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black codearts_cli/

# 代码检查
flake8 codearts_cli/
```

## 许可证

MIT License
