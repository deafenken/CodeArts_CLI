"""
CodeArts CLI Interactive Mode

Interactive REPL mode for chatting with AI Agent and executing commands.
支持理解和执行任意自然语言命令。
"""

import click
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Dict, Any
from prompt_toolkit import PromptSession, HTML
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.syntax import Syntax
from rich.text import Text

from codearts_cli.config import ConfigManager
from codearts_cli.agent_client import AgentClient
from codearts_cli.utils import print_info, print_success, print_error, print_warning

console = Console()


class InteractiveSession:
    """交互式会话，支持理解和执行任意自然语言命令。"""

    def __init__(self, config, config_manager):
        self.config = config
        self.config_manager = config_manager
        self.session = PromptSession(
            history=FileHistory(str(config_manager.get_config_dir() / "history.txt")),
            auto_suggest=AutoSuggestFromHistory(),
        )
        self.client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )
        self.messages = []
        self.current_dir = Path.cwd()

    def get_welcome_message(self) -> str:
        """获取欢迎消息。"""
        return """
🚀 CodeArts CLI - 智能交互模式

💬 用自然语言描述你的需求，AI 会理解并执行任何操作

📋 可用命令（以 / 开头）:
  /help       - 显示帮助信息
  /config     - 查看当前配置
  /pwd        - 显示当前工作目录
  /cd <path>  - 切换工作目录
  /ls         - 列出当前目录文件
  /clear      - 清空对话历史
  /exit, /q   - 退出交互模式

🤖 自然语言示例（直接输入即可）:
  "/turdy/SLK/code6 我想要你在这个目录工作，写一个py代码，连续输出从1-100"
  "帮我创建一个 FastAPI 项目"
  "读取 /path/to/file.py 这个文件"
  "修改 /path/to/code.py，添加错误处理"
  "运行这个 Python 文件"
  "执行 ls -la 命令"
  "删除这个文件"
  "列出当前目录的所有文件"
  "切换到 /home/user/projects 目录"

💡 提示: 直接输入自然语言描述你的需求即可

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

    def get_ai_system_prompt(self) -> str:
        """获取 AI 系统提示词。"""
        return """你是 CodeArts CLI 的智能 AI 助手，能够理解和执行用户的任意自然语言命令。

当前工作目录: {current_dir}

你可以执行以下操作（必须以 JSON 格式返回）:

1. **切换工作目录 (cd)** - 切换到指定目录
2. **列出文件 (ls)** - 列出目录内容
3. **创建文件 (create_file)** - 创建新文件并写入内容
4. **读取文件 (read_file)** - 读取文件内容
5. **修改文件 (update_file)** - 修改现有文件
6. **删除文件 (delete_file)** - 删除文件
7. **执行命令 (execute_command)** - 执行 shell 命令
8. **执行 Python 代码 (execute_python)** - 执行 Python 代码
9. **显示信息 (info)** - 显示说明信息

响应格式要求:
必须返回纯 JSON 格式，不要包含其他文字。格式如下:

{{
  "actions": [
    {{
      "type": "cd|ls|create_file|read_file|update_file|delete_file|execute_command|execute_python|info",
      "description": "操作的中文描述",
      "params": {{
        "path": "文件路径 (create_file/read_file/update_file/delete_file)",
        "content": "文件内容 (create_file/update_file)",
        "command": "要执行的命令 (execute_command)",
        "code": "要执行的 Python 代码 (execute_python)",
        "message": "要显示的信息 (info)"
      }}
    }}
  ]
}}

如果用户请求中包含路径，请提取出来作为工作目录。
如果用户要求创建或修改文件，请生成完整的代码内容。
如果用户要求执行命令，请提供完整的命令字符串。

只返回 JSON，不要返回任何其他内容。""".format(current_dir=str(self.current_dir))

    def execute_cd(self, path: str) -> None:
        """执行 cd 命令切换目录。"""
        target = Path(path)
        if not target.is_absolute():
            target = self.current_dir / path

        if target.exists() and target.is_dir():
            self.current_dir = target.resolve()
            print_success(f"切换目录: {self.current_dir}")
        else:
            print_error(f"目录不存在: {target}")

    def execute_ls(self, path: str = None) -> None:
        """列出目录内容。"""
        target = Path(path) if path else self.current_dir
        if not target.is_absolute():
            target = self.current_dir / target

        if target.exists() and target.is_dir():
            print_info(f"目录内容: {target}")
            try:
                items = sorted(target.iterdir(), key=lambda x: (not x.is_dir(), x.name))
                for item in items:
                    icon = "📁 " if item.is_dir() else "📄 "
                    print(f"  {icon}{item.name}")
            except PermissionError:
                print_error("没有权限访问此目录")
        else:
            print_error(f"目录不存在: {target}")

    def create_file(self, path: str, content: str) -> None:
        """创建文件并写入内容。"""
        target = Path(path)
        if not target.is_absolute():
            target = self.current_dir / path

        # 创建父目录
        target.parent.mkdir(parents=True, exist_ok=True)

        # 写入文件
        target.write_text(content, encoding='utf-8')
        print_success(f"文件已创建: {target}")

    def read_file(self, path: str) -> str:
        """读取文件内容。"""
        target = Path(path)
        if not target.is_absolute():
            target = self.current_dir / path

        if target.exists() and target.is_file():
            content = target.read_text(encoding='utf-8')
            print_info(f"读取文件: {target}")
            return content
        else:
            print_error(f"文件不存在: {target}")
            return ""

    def update_file(self, path: str, content: str) -> None:
        """修改文件内容。"""
        target = Path(path)
        if not target.is_absolute():
            target = self.current_dir / path

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')
        print_success(f"文件已更新: {target}")

    def delete_file(self, path: str) -> None:
        """删除文件。"""
        target = Path(path)
        if not target.is_absolute():
            target = self.current_dir / path

        if target.exists():
            if target.is_dir():
                import shutil
                shutil.rmtree(target)
            else:
                target.unlink()
            print_success(f"已删除: {target}")
        else:
            print_error(f"文件/目录不存在: {target}")

    def execute_command(self, command: str) -> None:
        """执行 shell 命令。"""
        print_info(f"执行命令: {command}")
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=self.current_dir
            )
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                console.print(f"[red]{result.stderr}[/red]")
            if result.returncode != 0:
                print_warning(f"命令返回码: {result.returncode}")
        except Exception as e:
            print_error(f"执行命令出错: {e}")

    def execute_python(self, code: str) -> None:
        """执行 Python 代码。"""
        print_info("执行 Python 代码:")
        console.print(Syntax(code, "python", theme="monokai"))

        # 创建执行环境
        exec_globals = {
            '__name__': '__main__',
            '__file__': str(self.current_dir),
            'current_dir': str(self.current_dir),
            'Path': Path,
            'print': print,
        }

        try:
            exec(code, exec_globals)
            print_success("代码执行完成")
        except Exception as e:
            print_error(f"代码执行出错: {e}")
            import traceback
            traceback.print_exc()

    def parse_ai_actions(self, response: str) -> List[Dict[str, Any]]:
        """解析 AI 响应为可执行的操作列表。"""
        actions = []

        # 清理响应文本
        response_text = response.strip()

        # 提取 JSON 内容
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        # 查找 JSON 对象
        json_pattern = r'\{[\s\S]*\}'
        matches = re.findall(json_pattern, response_text)

        for match in matches:
            try:
                data = json.loads(match)
                if 'actions' in data:
                    actions.extend(data['actions'])
                elif 'action' in data:
                    # 单个操作格式
                    actions.append(data['action'])
                elif 'type' in data:
                    # 直接是操作对象
                    actions.append(data)
            except json.JSONDecodeError:
                continue

        return actions

    def execute_action(self, action: Dict[str, Any]) -> bool:
        """执行单个操作。返回是否继续执行后续操作。"""
        action_type = action.get('type', '')
        description = action.get('description', '')
        params = action.get('params', {})

        print_panel(f"操作: {description}", style="yellow")

        try:
            if action_type == 'cd':
                path = params.get('path', '')
                self.execute_cd(path)

            elif action_type == 'ls':
                path = params.get('path')
                self.execute_ls(path)

            elif action_type == 'create_file':
                path = params.get('path', '')
                content = params.get('content', '')
                self.create_file(path, content)

            elif action_type == 'read_file':
                path = params.get('path', '')
                content = self.read_file(path)
                if content:
                    console.print(Syntax(content, "python", theme="monokai"))

            elif action_type == 'update_file':
                path = params.get('path', '')
                content = params.get('content', '')
                self.update_file(path, content)

            elif action_type == 'delete_file':
                path = params.get('path', '')
                if click.confirm(f"确认删除: {path}?", default=False):
                    self.delete_file(path)

            elif action_type == 'execute_command':
                command = params.get('command', '')
                if click.confirm(f"执行命令: {command}?", default=True):
                    self.execute_command(command)

            elif action_type == 'execute_python':
                code = params.get('code', '')
                if click.confirm("执行 Python 代码?", default=True):
                    self.execute_python(code)

            elif action_type == 'info':
                message = params.get('message', '')
                print_info(message)

            else:
                print_warning(f"未知操作类型: {action_type}")

            return True

        except Exception as e:
            print_error(f"执行操作出错: {e}")
            import traceback
            traceback.print_exc()
            return False

    def ask_ai(self, message: str) -> str:
        """向 AI 提问并获取响应。"""
        # 更新系统提示词，包含当前工作目录
        system_prompt = self.get_ai_system_prompt()

        # 构建消息历史
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.messages)
        messages.append({"role": "user", "content": message})

        try:
            response = self.client.chat(messages)
            self.messages.append({"role": "user", "content": message})
            self.messages.append({"role": "assistant", "content": response.content})
            return response.content
        except Exception as e:
            print_error(f"AI 响应出错: {e}")
            return ""

    def handle_slash_command(self, command: str) -> bool:
        """处理斜杠命令。返回 (是否继续运行, 是否是有效斜杠命令)。"""
        parts = command.split()
        if not parts:
            return True, True

        cmd = parts[0].lower()
        args = parts[1:]

        # 定义有效的斜杠命令列表
        valid_commands = ["/help", "/config", "/pwd", "/cd", "/ls", "/clear", "/exit", "/q", "/quit"]

        # 如果不是已知的斜杠命令，说明是自然语言，让 AI 处理
        if cmd not in valid_commands:
            return True, False

        # 处理已知的斜杠命令
        if cmd in ["/exit", "/q", "/quit"]:
            return False, True

        elif cmd == "/help":
            console.print(self.get_welcome_message())

        elif cmd == "/config":
            from codearts_cli.utils import print_output
            print_output(self.config.to_dict(), "table")

        elif cmd == "/pwd":
            print_info(f"当前工作目录: {self.current_dir}")

        elif cmd == "/cd":
            if args:
                self.execute_cd(args[0])
            else:
                print_info("用法: /cd <路径>")

        elif cmd == "/ls":
            path = args[0] if args else None
            self.execute_ls(path)

        elif cmd == "/clear":
            self.messages = []
            print_success("对话历史已清空")

        return True, True

    def run(self) -> None:
        """运行交互式会话。"""
        console.print(self.get_welcome_message())
        print_info(f"当前工作目录: {self.current_dir}\n")

        while True:
            try:
                # 显示当前目录作为提示
                prompt_text = f"[{self.current_dir.name}] >>> "
                user_input = self.session.prompt(prompt_text).strip()

                if not user_input:
                    continue

                # 处理斜杠命令（只处理已知命令，其他交给 AI）
                if user_input.startswith("/"):
                    keep_running, is_valid_cmd = self.handle_slash_command(user_input)
                    if not keep_running:
                        console.print("[green]再见！[/green]")
                        break
                    if is_valid_cmd:
                        continue  # 是有效斜杠命令，继续等待下一次输入
                    # 不是有效斜杠命令，说明是自然语言，让 AI 处理

                # 与 AI 对话
                console.print()
                with console.status("[bold cyan]AI 分析中...", spinner="dots"):
                    response = self.ask_ai(user_input)

                if not response:
                    continue

                # 解析并执行 AI 返回的操作
                console.print()
                actions = self.parse_ai_actions(response)

                if not actions:
                    # 如果没有解析到操作，直接显示响应
                    console.print(Panel(Markdown(response), title="AI 回答", border_style="blue"))
                else:
                    # 显示 AI 原始响应（可选）
                    console.print(Panel(Markdown(response), title="AI 响应", border_style="cyan"))

                    # 询问是否执行操作
                    if click.confirm("\n是否执行 AI 建议的操作?", default=True):
                        for action in actions:
                            console.print()
                            if not self.execute_action(action):
                                break

                print()

            except KeyboardInterrupt:
                console.print("\n[yellow]输入 Ctrl+C 退出[/yellow]")
                console.print("[green]再见！[/green]")
                break
            except EOFError:
                console.print("\n[green]再见！[/green]")
                break
            except Exception as e:
                print_error(f"发生错误: {e}")
                import traceback
                traceback.print_exc()


@click.command()
@click.pass_context
def interactive(ctx):
    """进入交互模式，用自然语言与 AI 对话。"""
    config = ctx.obj["config"]
    config_manager = ctx.obj["config_manager"]

    if not config or not config.agent_api_key:
        print_error("AI Agent 未配置！请先运行: codearts agent init")
        return

    session = InteractiveSession(config, config_manager)
    session.run()
