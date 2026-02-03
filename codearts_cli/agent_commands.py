"""
CodeArts AI Agent Commands

CLI commands for AI Agent integration.
"""

import click
import json
from pathlib import Path
from typing import Optional

from codearts_cli.agent_client import AgentClient, AgentRequest
from codearts_cli.utils import (
    print_output,
    print_success,
    print_error,
    print_info,
    print_warning,
    confirm_action,
    prompt_input,
    print_panel,
    print_code,
)


@click.group()
def agent():
    """AI Agent integration commands for intelligent development."""
    pass


@agent.command()
@click.option("--api-key", "-k", required=True, help="AI Agent API key")
@click.option("--endpoint", "-e", default="https://api.codearts.example.com/agent",
              help="AI Agent API endpoint")
@click.option("--model", "-m", default="codearts-agent-v1", help="Model to use")
@click.option("--openai-format", is_flag=True, help="Use OpenAI-compatible API format (e.g., GLM, Claude)")
@click.pass_context
def init(ctx, api_key, endpoint, model, openai_format):
    """Initialize AI Agent configuration."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()

    print_info("Configuring AI Agent...")

    # Save AI Agent configuration
    updates = {
        "agent_api_key": api_key,
        "agent_api_endpoint": endpoint,
        "agent_model": model,
        "agent_use_openai_format": openai_format,
    }

    config = config_manager.update_config(updates)

    print_success("AI Agent configured successfully!")
    print_info(f"API Endpoint: {endpoint}")
    print_info(f"Model: {model}")
    if openai_format:
        print_info("Using OpenAI-compatible API format")


@agent.command("generate-code")
@click.option("--description", "-d", required=True, help="Code description")
@click.option("--language", "-l", default="python", help="Programming language")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option("--include-tests", is_flag=True, help="Include generated tests")
@click.option("--context", "-c", help="Context as JSON string")
@click.pass_context
def generate_code(ctx, description, language, output, include_tests, context):
    """Generate code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info("Generating code...")

        # Parse context if provided
        context_data = json.loads(context) if context else None

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Generate code
        result = client.generate_code(
            description=description,
            language=language,
            context=context_data,
            include_tests=include_tests,
        )

        if output:
            # Save to file
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            for filename, content in result.items():
                file_path = output_path / filename
                file_path.write_text(content)

            print_success(f"Code generated and saved to {output}")
            for filename in result.keys():
                print_info(f"  - {filename}")
        else:
            # Print to console
            print_panel("Generated Code", style="blue")
            for filename, content in result.items():
                print_info(f"\n# File: {filename}")
                print_code(content, language)

    except Exception as e:
        print_error(f"Failed to generate code: {e}")


@agent.command("generate-project")
@click.option("--description", "-d", required=True, help="Project description")
@click.option("--type", "-t", default="python", help="Project type")
@click.option("--output", "-o", type=click.Path(), required=True, help="Output directory")
@click.option("--features", "-f", multiple=True, help="Project features")
@click.pass_context
def generate_project(ctx, description, type, output, features):
    """Generate a complete project using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info("Generating project...")

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Generate project
        result = client.generate_project(
            project_description=description,
            project_type=type,
            features=list(features) if features else None,
        )

        # Create output directory
        output_path = Path(output)
        output_path.mkdir(parents=True, exist_ok=True)

        # Save files
        for filename, content in result.get("files", {}).items():
            file_path = output_path / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content)

        print_success(f"Project generated successfully at {output}")
        print_info(f"Files created: {len(result.get('files', {}))}")

    except Exception as e:
        print_error(f"Failed to generate project: {e}")


@agent.command("review")
@click.option("--file", "-f", type=click.Path(exists=True), required=True, help="File to review")
@click.option("--language", "-l", default="python", help="Programming language")
@click.option("--type", "-t", default="general",
              type=click.Choice(["general", "security", "performance", "style"]),
              help="Review type")
@click.option("--output", "-o", type=click.Path(), help="Output file for review report")
@click.pass_context
def review_code(ctx, file, language, type, output):
    """Review code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info(f"Reviewing {file}...")

        # Read file
        code = Path(file).read_text()

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Review code
        result = client.review_code(code, language=language, review_type=type)

        # Display review
        print_panel("Code Review Report", style="yellow")

        if result.get("overall"):
            print_info("\n📊 Overall Assessment:")
            print(result["overall"])

        if result.get("issues"):
            print_warning(f"\n⚠️  Issues Found ({len(result['issues'])}):")
            for i, issue in enumerate(result["issues"], 1):
                print(f"  {i}. {issue}")

        if result.get("suggestions"):
            print_info(f"\n💡 Suggestions ({len(result['suggestions'])}):")
            for i, suggestion in enumerate(result["suggestions"], 1):
                print(f"  {i}. {suggestion}")

        if result.get("best_practices"):
            print_success(f"\n✅ Best Practices ({len(result['best_practices'])}):")
            for i, practice in enumerate(result["best_practices"], 1):
                print(f"  {i}. {practice}")

        if result.get("security"):
            print_error(f"\n🔒 Security Considerations ({len(result['security'])}):")
            for i, consideration in enumerate(result["security"], 1):
                print(f"  {i}. {consideration}")

        # Save to file if requested
        if output:
            report = json.dumps(result, indent=2)
            Path(output).write_text(report)
            print_success(f"\nReview report saved to {output}")

    except Exception as e:
        print_error(f"Failed to review code: {e}")


@agent.command("refactor")
@click.option("--file", "-f", type=click.Path(exists=True), required=True, help="File to refactor")
@click.option("--language", "-l", default="python", help="Programming language")
@click.option("--type", "-t", default="general",
              type=click.Choice(["general", "optimization", "modernization"]),
              help="Refactoring type")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option("--in-place", "-i", is_flag=True, help="Refactor file in place")
@click.pass_context
def refactor_code(ctx, file, language, type, output, in_place):
    """Refactor code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info(f"Refactoring {file}...")

        # Read file
        code = Path(file).read_text()

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Refactor code
        result = client.refactor_code(code, language=language, refactoring_type=type)

        # Determine output path
        if in_place:
            output_path = Path(file)
        elif output:
            output_path = Path(output)
        else:
            output_path = Path(file).stem + "_refactored" + Path(file).suffix

        # Save refactored code
        output_path.write_text(result.get("refactored", ""))

        print_success(f"Code refactored and saved to {output_path}")

        # Show explanation
        if result.get("explanation"):
            print_panel("Refactoring Explanation", style="blue")
            print(result["explanation"])

    except Exception as e:
        print_error(f"Failed to refactor code: {e}")


@agent.command("document")
@click.option("--file", "-f", type=click.Path(exists=True), required=True, help="File to document")
@click.option("--type", "-t", default="docstring",
              type=click.Choice(["docstring", "readme", "api"]),
              help="Documentation type")
@click.option("--language", "-l", default="python", help="Programming language")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.pass_context
def generate_documentation(ctx, file, type, language, output):
    """Generate documentation for code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info(f"Generating documentation for {file}...")

        # Read file
        code = Path(file).read_text()

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Generate documentation
        documentation = client.generate_documentation(code, doc_type=type, language=language)

        # Determine output path
        if output:
            output_path = Path(output)
        elif type == "readme":
            output_path = Path(file).parent / "README.md"
        elif type == "api":
            output_path = Path(file).parent / "API.md"
        else:
            output_path = Path(file).stem + "_docs.md"

        # Save documentation
        output_path.write_text(documentation)

        print_success(f"Documentation generated and saved to {output_path}")

        # Preview documentation
        print_panel("Documentation Preview", style="green")
        print(documentation[:500] + "..." if len(documentation) > 500 else documentation)

    except Exception as e:
        print_error(f"Failed to generate documentation: {e}")


@agent.command("test")
@click.option("--file", "-f", type=click.Path(exists=True), required=True, help="File to test")
@click.option("--framework", default="pytest", help="Test framework")
@click.option("--language", "-l", default="python", help="Programming language")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.pass_context
def generate_tests(ctx, file, framework, language, output):
    """Generate tests for code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info(f"Generating tests for {file}...")

        # Read file
        code = Path(file).read_text()

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Generate tests
        tests = client.generate_tests(code, test_framework=framework, language=language)

        # Determine output path
        if output:
            output_path = Path(output)
        else:
            output_path = Path(file).stem + "_test" + Path(file).suffix

        # Save tests
        output_path.write_text(tests)

        print_success(f"Tests generated and saved to {output_path}")

        # Preview tests
        print_panel("Generated Tests Preview", style="blue")
        print_code(tests[:500] + "..." if len(tests) > 500 else tests, language)

    except Exception as e:
        print_error(f"Failed to generate tests: {e}")


@agent.command("explain")
@click.option("--file", "-f", type=click.Path(exists=True), required=True, help="File to explain")
@click.option("--language", "-l", default="python", help="Programming language")
@click.option("--detail", "-d", default="medium",
              type=click.Choice(["low", "medium", "high"]),
              help="Detail level")
@click.pass_context
def explain_code(ctx, file, language, detail):
    """Explain code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info(f"Explaining {file}...")

        # Read file
        code = Path(file).read_text()

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Explain code
        explanation = client.explain_code(code, language=language, detail_level=detail)

        # Display explanation
        print_panel("Code Explanation", style="cyan")
        print(explanation)

    except Exception as e:
        print_error(f"Failed to explain code: {e}")


@agent.command("chat")
@click.option("--message", "-m", required=True, help="Message to send")
@click.option("--model", help="Model to use")
@click.option("--temperature", type=float, default=0.7, help="Sampling temperature")
@click.pass_context
def chat(ctx, message, model, temperature):
    """Chat with AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
            use_openai_format=getattr(config, "agent_use_openai_format", False),
        )

        # Chat
        messages = [{"role": "user", "content": message}]
        response = client.chat(messages, model=model, temperature=temperature)

        # Display response
        print_panel("AI Agent Response", style="green")
        print(response.content)

        print_info(f"\nModel: {response.model}")
        print_info(f"Tokens used: {response.usage.get('total_tokens', 'N/A')}")

    except Exception as e:
        print_error(f"Failed to chat: {e}")


@agent.command("counter")
@click.option("--start", "-s", default=1, type=int, help="Start number")
@click.option("--end", "-e", default=100, type=int, help="End number")
@click.option("--errors", "-x", multiple=True, type=int, help="Numbers that will trigger errors")
@click.pass_context
def counter_demo(ctx, start, end, errors):
    """Interactive counter demo with LLM code generation.

    Counts from start to end, simulates errors at specified numbers.
    When an error occurs, you can use natural language to describe what you want,
    and the LLM will generate Python code to execute.
    """
    from codearts_cli.config import ConfigManager
    import time
    import sys

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    print_panel("交互式计数器演示 (1-100)", style="cyan")
    print_info("计数器将从 1 输出到 100，遇到错误时会暂停。")
    print_info("你可以用自然语言告诉 AI 你想做什么，AI 会生成并执行 Python 代码。")
    print_warning("\n模拟错误点: " + (", ".join(map(str, errors)) if errors else "50, 75"))

    # Default error numbers if none specified
    if not errors:
        errors = [50, 75]

    # Global variables accessible to generated code
    global_vars = {
        'current': start,
        'start': start,
        'end': end,
        'errors': list(errors),
        'print_info': print_info,
        'print_success': print_success,
        'print_error': print_error,
        'print_warning': print_warning,
        'print_panel': print_panel,
    }

    current = start
    while current <= end:
        try:
            print_info(f"数字: {current}")

            # Simulate error at specified numbers
            if current in errors:
                raise ValueError(f"模拟错误: 数字 {current} 触发了异常！")

            current += 1
            global_vars['current'] = current
            time.sleep(0.3)

        except Exception as e:
            print_error(f"\n[错误] {e}")
            print_warning(f"当前在数字 {current}，计数已暂停。")

            # Create agent client
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
                use_openai_format=getattr(config, "agent_use_openai_format", False),
            )

            # Error handling loop
            while True:
                try:
                    user_input = input("\n请输入自然语言描述你想做什么 (help/exit): ").strip()

                    if user_input.lower() in ['exit', 'quit', 'q']:
                        print_success("用户选择退出。")
                        return
                    elif user_input.lower() == 'help':
                        print_panel("帮助信息", style="yellow")
                        print_info("你可以用自然语言描述你想要 AI 做什么，例如：")
                        print_info("  - \"跳过这个数字继续\"")
                        print_info("  - \"继续输出到60\"")
                        print_info("  - \"跳过50和75\"")
                        print_info("  - \"输出奇数\"")
                        print_info("  - \"每次跳过2个数字\"")
                        print_info("  - \"倒序输出\"")
                        print_info("  - \"停止程序\"")
                        print_warning("\nAI 会根据你的描述生成 Python 代码并执行。")
                        continue

                    # Use LLM to generate Python code
                    print_info("\n[AI 生成代码中...]")

                    prompt = f"""你是一个 Python 代码生成助手。

当前状态:
- 当前数字: current = {current}
- 起始数字: start = {start}
- 结束数字: end = {end}
- 错误点列表: errors = {errors}

可用的函数:
- print_info(msg) - 打印信息
- print_success(msg) - 打印成功消息
- print_error(msg) - 打印错误消息
- print_warning(msg) - 打印警告消息

用户需求: "{user_input}"

请根据用户需求生成 Python 代码来满足用户的要求。

注意:
1. 你只能修改 current, start, end, errors 这些变量的值
2. 代码必须是可以直接执行的
3. 不要使用 input() 或 print() (请使用提供的函数)
4. 如果用户想停止程序，设置变量 stop_program = True
5. 如果用户想跳过某些错误点，可以修改 errors 列表
6. 返回的代码要简洁、直接

只返回 Python 代码，不要有其他文字说明。代码应该放在 ```python ``` 代码块中。"""

                    messages = [
                        {"role": "system", "content": "你是一个 Python 代码生成助手，只返回可执行的 Python 代码。"},
                        {"role": "user", "content": prompt}
                    ]

                    response = client.chat(messages)

                    # Extract Python code from response
                    import re
                    code_text = response.content.strip()

                    # Extract code from markdown code block
                    if "```python" in code_text:
                        code_text = code_text.split("```python")[1].split("```")[0].strip()
                    elif "```" in code_text:
                        code_text = code_text.split("```")[1].split("```")[0].strip()

                    # Remove "python:" prefix if present
                    if code_text.startswith("python:"):
                        code_text = code_text[7:].strip()

                    print_panel("AI 生成的代码", style="blue")
                    print_code(code_text, "python")

                    # Confirm execution
                    if not confirm_action("\n是否执行这段代码?", default=True):
                        print_warning("代码未执行，请重新输入。")
                        continue

                    # Update global variables
                    global_vars['current'] = current
                    global_vars['start'] = start
                    global_vars['end'] = end
                    global_vars['errors'] = list(errors)

                    # Add stop_program flag
                    global_vars['stop_program'] = False

                    # Execute the generated code
                    try:
                        exec(code_text, global_vars)

                        # Update local variables from global
                        if 'current' in global_vars:
                            current = global_vars['current']
                        if 'end' in global_vars:
                            end = global_vars['end']
                        if 'errors' in global_vars:
                            errors = global_vars['errors']

                        # Check if user wants to stop
                        if global_vars.get('stop_program', False):
                            print_success("程序已停止。")
                            return

                        # Continue counting
                        print_info("\n继续计数...\n")
                        break

                    except Exception as exec_e:
                        print_error(f"执行 AI 生成的代码时出错: {exec_e}")
                        print_warning("请重新描述你的需求。")
                        continue

                except KeyboardInterrupt:
                    print_warning("\n用户中断。")
                    print_success("再见！")
                    return
                except Exception as inner_e:
                    print_error(f"处理出错: {inner_e}")
                    import traceback
                    traceback.print_exc()
                    continue

    print_success(f"\n计数完成！已输出从 {start} 到 {end} 的数字。")
