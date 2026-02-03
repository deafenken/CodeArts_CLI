"""
CodeArts AI Agent Workflow Commands

CLI commands for AI-powered project development workflows.
"""

import click
import json
from pathlib import Path
from typing import Optional, List

from codearts_cli.agent_client import AgentClient
from codearts_cli.agent_workflow import AgentWorkflow, ProjectContext, DevelopmentTask
from codearts_cli.utils import (
    print_success,
    print_error,
    print_info,
    print_warning,
    print_panel,
    print_code,
    confirm_action,
)


@click.group()
def workflow():
    """AI Agent workflow commands for project development."""
    pass


@workflow.command("init")
@click.option("--name", "-n", required=True, help="Project name")
@click.option("--type", "-t", default="web", help="Project type (web, cli, library, etc.)")
@click.option("--description", "-d", required=True, help="Project description")
@click.option("--tech-stack", help="Tech stack (comma-separated)")
@click.option("--features", help="Features (comma-separated)")
@click.option("--output", "-o", type=click.Path(), default=".", help="Output directory")
@click.pass_context
def init_project(ctx, name, type, description, tech_stack, features, output):
    """Initialize a new project with AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        print_info(f"Initializing project: {name}")
        print_info(f"Type: {type}")
        print_info(f"Description: {description}")

        # Parse tech stack and features
        tech_list = [t.strip() for t in tech_stack.split(",")] if tech_stack else []
        feature_list = [f.strip() for f in features.split(",")] if features else []

        # Create agent client
        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
        )

        # Create workflow
        workflow = AgentWorkflow(client)

        # Initialize project
        context = workflow.initialize_project(
            project_name=name,
            project_type=type,
            description=description,
            tech_stack=tech_list,
            features=feature_list,
        )

        print_success("Project initialized successfully!")
        print_panel("Project Context", style="green")
        print(f"Name: {context.project_name}")
        print(f"Type: {context.project_type}")
        print(f"Tech Stack: {', '.join(context.tech_stack)}")
        print(f"Features: {', '.join(context.features)}")
        print(f"\nTasks Generated: {len(workflow.tasks)}")

        # Save workflow state
        save_workflow_state(workflow, Path(output) / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to initialize project: {e}")


@workflow.command("create-file")
@click.option("--file", "-f", required=True, help="File path to create")
@click.option("--description", "-d", required=True, help="File description")
@click.option("--context", "-c", help="Additional context (JSON)")
@click.option("--output", "-o", type=click.Path(), help="Output directory")
@click.pass_context
def create_file(ctx, file, description, context, output):
    """Create a new file using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Load workflow state
        output_dir = Path(output) if output else Path.cwd()
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        print_info(f"Creating file: {file}")

        # Parse context
        context_data = json.loads(context) if context else None

        # Create file
        content = workflow.create_new_file(file, description, context_data)

        # Save file
        file_path = output_dir / file
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)

        print_success(f"File created: {file_path}")
        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to create file: {e}")


@workflow.command("modify-file")
@click.option("--file", "-f", required=True, type=click.Path(exists=True), help="File to modify")
@click.option("--request", "-r", required=True, help="Modification request")
@click.option("--output", "-o", type=click.Path(), help="Output directory")
@click.pass_context
def modify_file(ctx, file, request, output):
    """Modify an existing file using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Load workflow state
        output_dir = Path(output) if output else Path.cwd()
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        print_info(f"Modifying file: {file}")

        # Read current content
        current_content = Path(file).read_text()

        # Modify file
        modified_content = workflow.modify_file(file, current_content, request)

        # Save modified file
        Path(file).write_text(modified_content)

        print_success(f"File modified: {file}")
        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to modify file: {e}")


@workflow.command("refactor")
@click.option("--file", "-f", required=True, type=click.Path(exists=True), help="File to refactor")
@click.option("--goal", "-g", required=True, help="Refactoring goal")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option("--in-place", "-i", is_flag=True, help="Refactor file in place")
@click.pass_context
def refactor_file(ctx, file, goal, output, in_place):
    """Refactor code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Load workflow state
        output_dir = Path(output).parent if output else Path.cwd()
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        print_info(f"Refactoring file: {file}")
        print_info(f"Goal: {goal}")

        # Read current content
        current_content = Path(file).read_text()

        # Refactor code
        result = workflow.refactor_code(file, current_content, goal)

        # Determine output path
        if in_place:
            output_path = Path(file)
        elif output:
            output_path = Path(output)
        else:
            output_path = Path(file).stem + "_refactored" + Path(file).suffix

        # Save refactored code
        output_path.write_text(result["refactored_code"])

        print_success(f"Code refactored: {output_path}")

        # Show explanation
        if result["explanation"]:
            print_panel("Refactoring Explanation", style="blue")
            print(result["explanation"])

        if result["benefits"]:
            print_info("\nBenefits:")
            for benefit in result["benefits"]:
                print(f"  • {benefit}")

        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to refactor code: {e}")


@workflow.command("test")
@click.option("--file", "-f", required=True, type=click.Path(exists=True), help="File to test")
@click.option("--framework", default="pytest", help="Test framework")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.pass_context
def generate_tests(ctx, file, framework, output):
    """Generate tests for code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Load workflow state
        output_dir = Path(output).parent if output else Path.cwd()
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        print_info(f"Generating tests for: {file}")

        # Read file content
        code_content = Path(file).read_text()

        # Generate tests
        tests = workflow.generate_tests(file, code_content, framework)

        # Determine output path
        if output:
            output_path = Path(output)
        else:
            output_path = Path(file).stem + "_test" + Path(file).suffix

        # Save tests
        output_path.write_text(tests)

        print_success(f"Tests generated: {output_path}")
        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to generate tests: {e}")


@workflow.command("debug")
@click.option("--file", "-f", required=True, type=click.Path(exists=True), help="File with error")
@click.option("--error", "-e", required=True, help="Error message")
@click.pass_context
def debug_code(ctx, file, error):
    """Debug code using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Load workflow state
        output_dir = Path(file).parent
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        print_info(f"Debugging file: {file}")
        print_info(f"Error: {error}")

        # Read file content
        code_content = Path(file).read_text()

        # Debug code
        result = workflow.debug_code(file, code_content, error)

        # Display results
        print_panel("Debugging Results", style="yellow")

        if result["root_cause"]:
            print_error("\nRoot Cause:")
            print(result["root_cause"])

        if result["fixed_code"]:
            print_success("\nFixed Code:")
            print_code(result["fixed_code"])

        if result["explanation"]:
            print_info("\nExplanation:")
            print(result["explanation"])

        if result["prevention"]:
            print_warning("\nPrevention Suggestions:")
            for suggestion in result["prevention"]:
                print(f"  • {suggestion}")

        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to debug code: {e}")


@workflow.command("review")
@click.option("--pr", "-p", type=click.Path(exists=True), help="PR description file")
@click.option("--files", "-f", multiple=True, type=click.Path(exists=True), help="Files to review")
@click.pass_context
def review_pr(ctx, pr, files):
    """Review a pull request using AI Agent."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    if not files:
        print_error("No files provided for review.")
        return

    try:
        print_info("Reviewing pull request...")

        # Load workflow state
        output_dir = Path(files[0]).parent
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        # Read PR description
        pr_description = ""
        if pr:
            pr_description = Path(pr).read_text()

        # Read files
        file_contents = {}
        for file_path in files:
            file_contents[file_path] = Path(file_path).read_text()

        # Review PR
        review = workflow.review_pull_request(file_contents, pr_description)

        # Display review
        print_panel("Pull Request Review", style="cyan")

        if review["overall_assessment"]:
            print_info("\nOverall Assessment:")
            print(review["overall_assessment"])

        if review["issues"]:
            print_warning(f"\nIssues Found ({len(review['issues'])}):")
            for issue in review["issues"]:
                print(f"  • {issue}")

        if review["security_concerns"]:
            print_error(f"\nSecurity Concerns ({len(review['security_concerns'])}):")
            for concern in review["security_concerns"]:
                print(f"  • {concern}")

        if review["performance_considerations"]:
            print_info(f"\nPerformance Considerations ({len(review['performance_considerations'])}):")
            for consideration in review["performance_considerations"]:
                print(f"  • {consideration}")

        if review["suggestions"]:
            print_success(f"\nSuggestions ({len(review['suggestions'])}):")
            for suggestion in review["suggestions"]:
                print(f"  • {suggestion}")

        print_warning(f"\nRecommendation: {review['recommendation'].upper()}")

        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to review PR: {e}")


@workflow.command("chat")
@click.option("--message", "-m", required=True, help="Message to send")
@click.option("--no-context", is_flag=True, help="Don't include project context")
@click.pass_context
def chat_session(ctx, message, no_context):
    """Chat with AI Agent about the project."""
    from codearts_cli.config import ConfigManager

    config_manager = ConfigManager()
    config = config_manager.load_config()

    if not config.agent_api_key:
        print_error("AI Agent not configured. Run 'codearts agent init' first.")
        return

    try:
        # Load workflow state
        output_dir = Path.cwd()
        workflow = load_workflow_state(output_dir)

        if not workflow:
            print_warning("No workflow state found. Starting new session...")
            client = AgentClient(
                api_key=config.agent_api_key,
                api_endpoint=config.agent_api_endpoint,
                model=config.agent_model,
            )
            workflow = AgentWorkflow(client)

        print_info("You:")
        print(message)

        # Chat
        response = workflow.chat(message, include_context=not no_context)

        print_panel("AI Agent", style="green")
        print(response)

        save_workflow_state(workflow, output_dir / ".workflow.json")

    except Exception as e:
        print_error(f"Failed to chat: {e}")


@workflow.command("status")
@click.option("--output", "-o", type=click.Path(), default=".", help="Project directory")
@click.pass_context
def workflow_status(ctx, output):
    """Show workflow status."""
    output_dir = Path(output)
    workflow = load_workflow_state(output_dir)

    if not workflow:
        print_warning("No workflow state found.")
        return

    summary = workflow.get_project_summary()

    print_panel("Workflow Status", style="blue")

    if summary["context"]:
        ctx = summary["context"]
        print(f"\nProject: {ctx['project_name']}")
        print(f"Type: {ctx['project_type']}")
        print(f"Tech Stack: {', '.join(ctx['tech_stack'])}")
        print(f"Features: {', '.join(ctx['features'])}")

    print(f"\nTasks: {len(summary['tasks'])}")
    for task in summary["tasks"]:
        status_icon = "✓" if task["status"] == "completed" else "○"
        print(f"  {status_icon} [{task['priority'].upper()}] {task['description']}")

    print(f"\nConversation Messages: {summary['conversation_length']}")


@workflow.command("export")
@click.option("--output", "-o", type=click.Path(), default=".", help="Output directory")
@click.pass_context
def export_project(ctx, output):
    """Export all project files."""
    output_dir = Path(output)
    workflow = load_workflow_state(output_dir)

    if not workflow:
        print_error("No workflow state found.")
        return

    try:
        print_info("Exporting project files...")
        workflow.export_project(output_dir)
        print_success(f"Project exported to {output_dir}")

    except Exception as e:
        print_error(f"Failed to export project: {e}")


def save_workflow_state(workflow: AgentWorkflow, state_file: Path) -> None:
    """Save workflow state to file.

    Args:
        workflow: AgentWorkflow instance
        state_file: Path to state file
    """
    state = {
        "context": workflow.project_context.__dict__ if workflow.project_context else None,
        "tasks": [task.__dict__ for task in workflow.tasks],
        "conversation": workflow.conversation_history,
    }

    state_file.write_text(json.dumps(state, indent=2))


def load_workflow_state(state_dir: Path) -> Optional[AgentWorkflow]:
    """Load workflow state from file.

    Args:
        state_dir: Directory containing state file

    Returns:
        AgentWorkflow instance or None
    """
    state_file = state_dir / ".workflow.json"

    if not state_file.exists():
        return None

    try:
        state = json.loads(state_file.read_text())

        # Create client
        from codearts_cli.config import ConfigManager
        config_manager = ConfigManager()
        config = config_manager.load_config()

        client = AgentClient(
            api_key=config.agent_api_key,
            api_endpoint=config.agent_api_endpoint,
            model=config.agent_model,
        )

        # Create workflow
        workflow = AgentWorkflow(client)

        # Restore state
        if state.get("context"):
            workflow.project_context = ProjectContext(**state["context"])

        if state.get("tasks"):
            workflow.tasks = [DevelopmentTask(**task) for task in state["tasks"]]

        if state.get("conversation"):
            workflow.conversation_history = state["conversation"]

        return workflow

    except Exception as e:
        print_warning(f"Failed to load workflow state: {e}")
        return None
