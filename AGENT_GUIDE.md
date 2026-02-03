# CodeArts CLI - AI Agent 使用指南

CodeArts CLI 集成了强大的 AI Agent 功能，可以通过输入 API 进行智能化的项目开发。本指南将详细介绍如何使用 AI Agent 进行项目开发。

## 🚀 快速开始

### 1. 配置 AI Agent

首先需要配置 AI Agent 的 API 密钥：

```bash
codearts agent init \
  --api-key YOUR_API_KEY \
  --endpoint https://api.codearts.example.com/agent \
  --model codearts-agent-v1
```

### 2. 初始化项目

使用 AI Agent 初始化一个新项目：

```bash
codearts workflow init \
  --name "My Awesome Project" \
  --type web \
  --description "A modern web application" \
  --tech-stack "python,fastapi,react,postgresql" \
  --features "user-authentication,api-rest,dashboard" \
  --output ./my-project
```

## 📋 核心功能

### 项目开发工作流

CodeArts CLI 的 AI Agent 提供了完整的项目开发工作流，包括：

#### 1. 项目初始化

```bash
codearts workflow init \
  --name "Project Name" \
  --type web \
  --description "Project description" \
  --tech-stack "python,fastapi" \
  --features "feature1,feature2"
```

**参数说明：**
- `--name`: 项目名称
- `--type`: 项目类型（web, cli, library, api 等）
- `--description`: 项目描述
- `--tech-stack`: 技术栈（逗号分隔）
- `--features`: 功能列表（逗号分隔）
- `--output`: 输出目录

#### 2. 创建文件

```bash
codearts workflow create-file \
  --file "src/main.py" \
  --description "Main application entry point with FastAPI setup" \
  --output ./my-project
```

#### 3. 修改文件

```bash
codearts workflow modify-file \
  --file "src/main.py" \
  --request "Add user authentication endpoint with JWT tokens" \
  --output ./my-project
```

#### 4. 重构代码

```bash
codearts workflow refactor \
  --file "src/utils.py" \
  --goal "Optimize performance and improve code readability" \
  --in-place
```

#### 5. 生成测试

```bash
codearts workflow test \
  --file "src/main.py" \
  --framework pytest \
  --output tests/test_main.py
```

#### 6. 调试代码

```bash
codearts workflow debug \
  --file "src/main.py" \
  --error "TypeError: 'NoneType' object is not iterable"
```

#### 7. 代码审查

```bash
codearts workflow review \
  --pr pr_description.md \
  --files src/main.py src/utils.py src/models.py
```

### AI Agent 基础命令

#### 生成代码

```bash
codearts agent generate-code \
  --description "Create a REST API endpoint for user management" \
  --language python \
  --include-tests \
  --output src/api/users.py
```

#### 生成项目

```bash
codearts agent generate-project \
  --description "A full-stack e-commerce application" \
  --type python \
  --features "user-auth,product-catalog,shopping-cart,payment" \
  --output ./ecommerce-app
```

#### 代码审查

```bash
codearts agent review \
  --file src/main.py \
  --language python \
  --type security \
  --output review_report.json
```

#### 代码重构

```bash
codearts agent refactor \
  --file src/utils.py \
  --language python \
  --type optimization \
  --output src/utils_refactored.py
```

#### 生成文档

```bash
codearts agent document \
  --file src/main.py \
  --type readme \
  --language python \
  --output README.md
```

#### 生成测试

```bash
codearts agent test \
  --file src/main.py \
  --framework pytest \
  --language python \
  --output tests/test_main.py
```

#### 代码解释

```bash
codearts agent explain \
  --file src/main.py \
  --language python \
  --detail high
```

#### 对话模式

```bash
codearts agent chat \
  --message "How can I improve the performance of my database queries?"
```

## 💡 使用场景

### 场景 1: 从零开始创建项目

```bash
# 1. 初始化项目
codearts workflow init \
  --name "Task Manager API" \
  --type api \
  --description "REST API for task management" \
  --tech-stack "python,fastapi,sqlalchemy,postgresql" \
  --features "crud-operations,authentication,pagination" \
  --output ./task-manager

cd task-manager

# 2. 创建主要文件
codearts workflow create-file \
  --file "src/main.py" \
  --description "FastAPI application setup with database connection" \
  --output .

codearts workflow create-file \
  --file "src/models.py" \
  --description "SQLAlchemy models for Task and User" \
  --output .

codearts workflow create-file \
  --file "src/schemas.py" \
  --description "Pydantic schemas for request/response validation" \
  --output .

# 3. 生成测试
codearts workflow test \
  --file src/main.py \
  --framework pytest \
  --output tests/

# 4. 查看状态
codearts workflow status
```

### 场景 2: 代码重构和优化

```bash
# 1. 审查代码
codearts agent review \
  --file src/legacy_code.py \
  --language python \
  --type performance

# 2. 重构代码
codearts workflow refactor \
  --file src/legacy_code.py \
  --goal "Modernize code to use Python 3.10+ features and improve performance" \
  --in-place

# 3. 生成测试
codearts workflow test \
  --file src/legacy_code.py \
  --framework pytest \
  --output tests/test_legacy_code.py
```

### 场景 3: 调试和修复

```bash
# 1. 调试代码
codearts workflow debug \
  --file src/main.py \
  --error "ValueError: invalid literal for int() with base 10: 'abc'"

# 2. AI 会提供：
#    - 根本原因分析
#    - 修复后的代码
#    - 解释说明
#    - 预防建议
```

### 场景 4: Pull Request 审查

```bash
# 1. 创建 PR 描述文件
cat > pr_description.md << EOF
Add user authentication feature

Changes:
- Implement JWT token authentication
- Add login/logout endpoints
- Update user model with password hashing
EOF

# 2. 审查 PR
codearts workflow review \
  --pr pr_description.md \
  --files src/auth.py src/models.py src/routes.py

# 3. AI 会提供：
#    - 整体评估
#    - 发现的问题
#    - 安全考虑
#    - 性能考虑
#    - 改进建议
#    - 审批建议
```

### 场景 5: 交互式开发

```bash
# 1. 初始化项目
codearts workflow init \
  --name "Interactive App" \
  --type web \
  --description "Web application" \
  --tech-stack "python,flask" \
  --output ./interactive-app

cd interactive-app

# 2. 与 AI 对话
codearts workflow chat \
  --message "What's the best way to structure a Flask application?"

codearts workflow chat \
  --message "Create a user model with email and password fields"

codearts workflow chat \
  --message "Add authentication middleware"

# 3. 查看工作流状态
codearts workflow status
```

## 🔧 高级功能

### 工作流状态管理

CodeArts CLI 会自动保存工作流状态到 `.workflow.json` 文件，包括：

- 项目上下文
- 任务列表
- 对话历史

```bash
# 查看工作流状态
codearts workflow status

# 导出项目文件
codearts workflow export --output ./dist
```

### 上下文感知

AI Agent 会记住项目上下文，包括：

- 项目名称和类型
- 技术栈
- 功能列表
- 已创建的文件
- 对话历史

这使得 AI 能够提供更准确和相关的建议。

### 多轮对话

```bash
# 第一轮
codearts workflow chat \
  --message "How do I add pagination to my API?"

# 第二轮（AI 记得上下文）
codearts workflow chat \
  --message "Can you show me an example with cursor-based pagination?"

# 第三轮
codearts workflow chat \
  --message "What about filtering and sorting?"
```

## 📊 输出格式

### 代码审查报告

```json
{
  "overall_assessment": "The code is well-structured...",
  "issues": [
    "Missing input validation",
    "No error handling for database operations"
  ],
  "security_concerns": [
    "SQL injection vulnerability in query construction"
  ],
  "performance_considerations": [
    "N+1 query problem in user listing"
  ],
  "suggestions": [
    "Use parameterized queries",
    "Add pagination to list endpoints"
  ],
  "recommendation": "request_changes"
}
```

### 调试结果

```
🔍 Debugging Results

Root Cause:
The error occurs because the code tries to convert a string to an integer
without proper validation...

Fixed Code:
def convert_to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        raise InvalidInputError(f"Cannot convert '{value}' to integer")

Explanation:
The fix adds proper error handling and raises a custom exception...

Prevention Suggestions:
• Always validate input types before conversion
• Use custom exceptions for better error handling
• Add unit tests for edge cases
```

## 🛠️ 最佳实践

### 1. 清晰的描述

提供清晰、具体的描述：

```bash
# ✅ 好的描述
codearts workflow create-file \
  --file "src/api/users.py" \
  --description "Create REST API endpoints for user management with CRUD operations, including list, create, update, and delete. Use FastAPI with Pydantic schemas for validation and SQLAlchemy for database operations."

# ❌ 不好的描述
codearts workflow create-file \
  --file "src/api/users.py" \
  --description "user api"
```

### 2. 渐进式开发

逐步构建项目，而不是一次性完成：

```bash
# 第一步：创建基础结构
codearts workflow create-file \
  --file "src/main.py" \
  --description "Basic FastAPI application setup"

# 第二步：添加数据模型
codearts workflow create-file \
  --file "src/models.py" \
  --description "SQLAlchemy models for User and Task"

# 第三步：添加 API 端点
codearts workflow modify-file \
  --file "src/main.py" \
  --request "Add CRUD endpoints for User model"
```

### 3. 使用测试

始终为生成的代码创建测试：

```bash
codearts workflow test \
  --file src/main.py \
  --framework pytest \
  --output tests/
```

### 4. 代码审查

定期让 AI 审查代码：

```bash
codearts agent review \
  --file src/main.py \
  --type general \
  --output review.json
```

### 5. 维护上下文

保持工作流状态，让 AI 了解项目进展：

```bash
# 查看当前状态
codearts workflow status

# 与 AI 讨论下一步
codearts workflow chat \
  --message "What should I implement next?"
```

## 🔐 安全注意事项

1. **保护 API 密钥**：不要将 API 密钥提交到版本控制
2. **验证生成代码**：始终审查 AI 生成的代码
3. **测试生成代码**：在生产环境使用前充分测试
4. **安全审查**：使用 `--type security` 进行安全审查

## 📚 更多资源

- [主文档](README.md)
- [安装指南](INSTALL.md)
- [API 参考](API.md)
- [示例项目](examples/)

## 🤝 贡献

欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

## 📞 支持

如有问题，请：
- 提交 Issue: https://github.com/deafenken/CodeArts_CLI/issues
- 发送邮件: support@codearts.example.com
