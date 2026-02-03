# CodeArts CLI 安装指南

## Linux 系统安装

### 前置要求

- Python 3.8 或更高版本
- pip 包管理器
- Git（可选，用于从源码安装）

### 方法一：使用 pip 安装（推荐）

```bash
# 更新 pip
pip install --upgrade pip

# 安装 CodeArts CLI
pip install codearts-cli

# 验证安装
codearts --version
```

### 方法二：从源码安装

```bash
# 克隆仓库
git clone https://codearts.example.com/repo/codearts-cli.git
cd codearts-cli

# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -e .

# 验证安装
codearts --version
```

### 方法三：使用 setup.py 安装

```bash
# 下载源码包
wget https://codearts.example.com/downloads/codearts-cli-1.0.0.tar.gz
tar -xzf codearts-cli-1.0.0.tar.gz
cd codearts-cli-1.0.0

# 安装
pip install .

# 验证安装
codearts --version
```

## 配置

### 1. 初始化配置

```bash
codearts config init
```

按照提示输入以下信息：
- API 端点（例如：https://api.codearts.example.com）
- API 密钥
- API 密钥
- 请求超时（默认 30 秒）
- 是否验证 SSL（默认是）

### 2. 登录认证

```bash
codearts login
```

### 3. 验证配置

```bash
# 查看配置
codearts config show

# 测试连接
codearts project list
```

## 使用示例

### 项目管理

```bash
# 列出所有项目
codearts project list

# 创建新项目
codearts project create --name "My Project" --description "Test project"

# 获取项目详情
codearts project get <project_id>
```

### 流水线管理

```bash
# 列出流水线
codearts pipeline list --project-id <project_id>

# 运行流水线
codearts pipeline run <pipeline_id>

# 查看运行记录
codearts pipeline runs --pipeline-id <pipeline_id>
```

### 其他命令

查看所有可用命令：

```bash
codearts --help

codearts project --help
codearts pipeline --help
codearts repo --help
codearts build --help
codearts deploy --help
codearts environment --help
```

## 卸载

```bash
# 使用 pip 卸载
pip uninstall codearts-cli

# 删除配置文件
rm -rf ~/.codearts
```

## 故障排除

### 问题：找不到 codearts 命令

**解决方案：**

1. 检查 Python 脚本目录是否在 PATH 中：
```bash
python -m site --user-base
```

2. 添加到 PATH（通常在 ~/.bashrc 或 ~/.zshrc 中）：
```bash
export PATH="$HOME/.local/bin:$PATH"
```

3. 重新加载配置：
```bash
source ~/.bashrc  # 或 source ~/.zshrc
```

### 问题：权限错误

**解决方案：**

```bash
# 使用用户安装
pip install --user codearts-cli

# 或使用虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install codearts-cli
```

### 问题：依赖安装失败

**解决方案：**

```bash
# 更新 pip
pip install --upgrade pip

# 使用国内镜像源（如果在中国）
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple codearts-cli
```

### 问题：SSL 证书错误

**解决方案：**

```bash
# 禁用 SSL 验证（仅用于测试）
codearts config set --key verify_ssl --value false
```

## 高级配置

### 使用环境变量

创建 ~/.bashrc 或 ~/.zshrc 配置：

```bash
export CODEARTS_API_ENDPOINT="https://api.codearts.example.com"
export CODEARTS_API_KEY="your_api_key"
export CODEARTS_API_SECRET="your_api_secret"
export CODEARTS_TIMEOUT=30
export CODEARTS_VERIFY_SSL=true
export CODEARTS_OUTPUT_FORMAT=json
export CODEARTS_LOG_LEVEL=INFO
```

### 使用代理

```bash
# 设置 HTTP 代理
export HTTP_PROXY="http://proxy.example.com:8080"
export HTTPS_PROXY="http://proxy.example.com:8080"

# 或在配置中设置
codearts config set --key http_proxy --value "http://proxy.example.com:8080"
```

## 更新

```bash
# 更新到最新版本
pip install --upgrade codearts-cli

# 从源码更新
cd codearts-cli
git pull
pip install -e .
```

## 开发模式

如果您想参与开发：

```bash
# 克隆仓库
git clone https://codearts.example.com/repo/codearts-cli.git
cd codearts-cli

# 创建开发环境
python3 -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black codearts_cli/

# 类型检查
mypy codearts_cli/
```

## 支持

如果遇到问题，请：

1. 查看文档：https://codearts.example.com/docs
2. 提交问题：https://codearts.example.com/issues
3. 联系支持：support@codearts.example.com
