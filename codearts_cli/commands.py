"""
CodeArts CLI Commands

Command implementations for various CodeArts platform operations.
"""

import click
import json
from pathlib import Path
from typing import Optional, Dict, Any

from codearts_cli.client import CodeArtsClient
from codearts_cli.config import ConfigManager
from codearts_cli.utils import (
    print_output,
    print_success,
    print_error,
    print_info,
    print_warning,
    print_table,
    confirm_action,
    prompt_input,
    parse_filter_args,
)
from codearts_cli.agent_commands import agent
from codearts_cli.workflow_commands import workflow


@click.group(invoke_without_command=True)
@click.version_option(version="1.0.0")
@click.option("--config-dir", type=click.Path(), help="Custom configuration directory")
@click.option("--output", "-o", type=click.Choice(["json", "yaml", "table"]), default="json",
              help="Output format")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.pass_context
def cli(ctx, config_dir, output, verbose):
    """CodeArts CLI - Command line interface for CodeArts platform."""
    ctx.ensure_object(dict)
    ctx.obj["output_format"] = output
    ctx.obj["verbose"] = verbose

    # Initialize config manager
    config_manager = ConfigManager(config_dir)
    ctx.obj["config_manager"] = config_manager

    # Load configuration
    try:
        config = config_manager.load_config()
        ctx.obj["config"] = config
    except Exception as e:
        print_warning(f"Failed to load configuration: {e}")
        ctx.obj["config"] = None

    # If no subcommand is provided, start interactive mode
    if ctx.invoked_subcommand is None:
        from codearts_cli.interactive import InteractiveSession
        if not config or not config.agent_api_key:
            print_error("AI Agent 未配置！请先运行: codearts agent init")
            return
        session = InteractiveSession(config, config_manager)
        session.run()


# Configuration Commands
@cli.group()
def config():
    """Manage CodeArts CLI configuration."""
    pass


@config.command()
@click.pass_context
def init(ctx):
    """Initialize CodeArts CLI configuration."""
    config_manager = ctx.obj["config_manager"]

    print_info("Initializing CodeArts CLI configuration...")

    # Get API endpoint
    api_endpoint = prompt_input(
        "API Endpoint",
        default="https://api.codearts.example.com"
    )

    # Get API credentials
    api_key = prompt_input("API Key", password=True)
    api_secret = prompt_input("API Secret", password=True)

    # Get optional settings
    timeout = prompt_input("Request Timeout (seconds)", default="30")
    verify_ssl = confirm_action("Verify SSL?", default=True)

    # Update configuration
    updates = {
        "api_endpoint": api_endpoint,
        "api_key": api_key,
        "api_secret": api_secret,
        "timeout": int(timeout),
        "verify_ssl": verify_ssl,
    }

    config = config_manager.update_config(updates)
    print_success("Configuration saved successfully!")
    print_info(f"Config file: {config_manager.config_file}")


@config.command()
@click.pass_context
def show(ctx):
    """Show current configuration."""
    config_manager = ctx.obj["config_manager"]
    config = config_manager.load_config()

    print_output(config.to_dict(), ctx.obj["output_format"])


@config.command()
@click.option("--key", "-k", required=True, help="Configuration key")
@click.option("--value", "-v", required=True, help="Configuration value")
@click.pass_context
def set(ctx, key, value):
    """Set configuration value."""
    config_manager = ctx.obj["config_manager"]

    # Convert value to appropriate type
    if key in ["timeout"]:
        value = int(value)
    elif key in ["verify_ssl"]:
        value = value.lower() in ("true", "1", "yes")

    config = config_manager.update_config({key: value})
    print_success(f"Configuration updated: {key} = {value}")


@config.command()
@click.pass_context
def clear(ctx):
    """Clear all configuration."""
    config_manager = ctx.obj["config_manager"]

    if confirm_action("Are you sure you want to clear all configuration?"):
        config_manager.clear_config()
        print_success("Configuration cleared successfully!")


# Authentication Commands
@cli.command()
@click.option("--api-key", "-k", help="API key")
@click.option("--api-secret", "-s", help="API secret")
@click.pass_context
def login(ctx, api_key, api_secret):
    """Authenticate with CodeArts platform."""
    config_manager = ctx.obj["config_manager"]
    config = config_manager.load_config()

    # Use provided credentials or from config
    key = api_key or config.api_key
    secret = api_secret or config.api_secret

    if not key or not secret:
        print_error("API key and secret are required. Use 'codearts config init' to set up credentials.")
        return

    try:
        print_info("Authenticating...")
        client = CodeArtsClient(config)
        result = client.authenticate(key, secret)

        # Save tokens to config
        config_manager.update_config({
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
        })

        print_success("Authentication successful!")
        print_info(f"Token expires in {result.get('expires_in', 3600)} seconds")

    except Exception as e:
        print_error(f"Authentication failed: {e}")


@cli.command()
@click.pass_context
def logout(ctx):
    """Logout from CodeArts platform."""
    config_manager = ctx.obj["config_manager"]

    if confirm_action("Are you sure you want to logout?"):
        config_manager.update_config({
            "access_token": None,
            "refresh_token": None,
        })
        print_success("Logged out successfully!")


# Project Commands
@cli.group()
def project():
    """Manage CodeArts projects."""
    pass


@project.command("list")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_projects(ctx, page, page_size):
    """List all projects."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        projects = client.list_projects(page=page, page_size=page_size)

        print_output(projects, ctx.obj["output_format"])
        print_info(f"Total: {len(projects)} projects")

    except Exception as e:
        print_error(f"Failed to list projects: {e}")


@project.command("get")
@click.argument("project_id")
@click.pass_context
def get_project(ctx, project_id):
    """Get project details."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        project = client.get_project(project_id)

        print_output(project, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to get project: {e}")


@project.command("create")
@click.option("--name", "-n", required=True, help="Project name")
@click.option("--description", "-d", help="Project description")
@click.option("--visibility", default="private",
              type=click.Choice(["private", "public", "internal"]),
              help="Project visibility")
@click.pass_context
def create_project(ctx, name, description, visibility):
    """Create a new project."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        project = client.create_project(
            name=name,
            description=description,
            visibility=visibility,
        )

        print_success("Project created successfully!")
        print_output(project, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to create project: {e}")


@project.command("update")
@click.argument("project_id")
@click.option("--name", "-n", help="Project name")
@click.option("--description", "-d", help="Project description")
@click.option("--visibility", type=click.Choice(["private", "public", "internal"]),
              help="Project visibility")
@click.pass_context
def update_project(ctx, project_id, name, description, visibility):
    """Update project details."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        project = client.update_project(
            project_id=project_id,
            name=name,
            description=description,
            visibility=visibility,
        )

        print_success("Project updated successfully!")
        print_output(project, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to update project: {e}")


@project.command("delete")
@click.argument("project_id")
@click.option("--force", "-f", is_flag=True, help="Force delete without confirmation")
@click.pass_context
def delete_project(ctx, project_id, force):
    """Delete a project."""
    config = ctx.obj["config"]

    if not force and not confirm_action(f"Are you sure you want to delete project {project_id}?"):
        print_info("Delete operation cancelled")
        return

    try:
        client = CodeArtsClient(config)
        client.delete_project(project_id)

        print_success("Project deleted successfully!")

    except Exception as e:
        print_error(f"Failed to delete project: {e}")


# Pipeline Commands
@cli.group()
def pipeline():
    """Manage CodeArts pipelines."""
    pass


@pipeline.command("list")
@click.option("--project-id", help="Filter by project ID")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_pipelines(ctx, project_id, page, page_size):
    """List all pipelines."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        pipelines = client.list_pipelines(
            project_id=project_id,
            page=page,
            page_size=page_size,
        )

        print_output(pipelines, ctx.obj["output_format"])
        print_info(f"Total: {len(pipelines)} pipelines")

    except Exception as e:
        print_error(f"Failed to list pipelines: {e}")


@pipeline.command("get")
@click.argument("pipeline_id")
@click.pass_context
def get_pipeline(ctx, pipeline_id):
    """Get pipeline details."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        pipeline = client.get_pipeline(pipeline_id)

        print_output(pipeline, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to get pipeline: {e}")


@pipeline.command("create")
@click.option("--project-id", "-p", required=True, help="Project ID")
@click.option("--name", "-n", required=True, help="Pipeline name")
@click.option("--config", "-c", required=True, type=click.Path(exists=True),
              help="Pipeline configuration file (JSON)")
@click.option("--description", "-d", help="Pipeline description")
@click.pass_context
def create_pipeline(ctx, project_id, name, config, description):
    """Create a new pipeline."""
    main_config = ctx.obj["config"]

    try:
        # Load pipeline configuration from file
        with open(config, 'r') as f:
            pipeline_config = json.load(f)

        client = CodeArtsClient(main_config)
        pipeline = client.create_pipeline(
            project_id=project_id,
            name=name,
            config=pipeline_config,
            description=description,
        )

        print_success("Pipeline created successfully!")
        print_output(pipeline, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to create pipeline: {e}")


@pipeline.command("run")
@click.argument("pipeline_id")
@click.option("--variables", "-v", multiple=True, help="Pipeline variables (key=value)")
@click.pass_context
def run_pipeline(ctx, pipeline_id, variables):
    """Run a pipeline."""
    config = ctx.obj["config"]

    try:
        # Parse variables
        vars_dict = parse_filter_args(variables)

        client = CodeArtsClient(config)
        result = client.run_pipeline(pipeline_id, variables=vars_dict)

        print_success("Pipeline started successfully!")
        print_output(result, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to run pipeline: {e}")


@pipeline.command("runs")
@click.option("--pipeline-id", help="Filter by pipeline ID")
@click.option("--status", help="Filter by status")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_pipeline_runs(ctx, pipeline_id, status, page, page_size):
    """List pipeline runs."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        runs = client.list_pipeline_runs(
            pipeline_id=pipeline_id,
            status=status,
            page=page,
            page_size=page_size,
        )

        print_output(runs, ctx.obj["output_format"])
        print_info(f"Total: {len(runs)} runs")

    except Exception as e:
        print_error(f"Failed to list pipeline runs: {e}")


# Repository Commands
@cli.group()
def repo():
    """Manage CodeArts repositories."""
    pass


@repo.command("list")
@click.option("--project-id", help="Filter by project ID")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_repos(ctx, project_id, page, page_size):
    """List all repositories."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        repos = client.list_repositories(
            project_id=project_id,
            page=page,
            page_size=page_size,
        )

        print_output(repos, ctx.obj["output_format"])
        print_info(f"Total: {len(repos)} repositories")

    except Exception as e:
        print_error(f"Failed to list repositories: {e}")


@repo.command("get")
@click.argument("repo_id")
@click.pass_context
def get_repo(ctx, repo_id):
    """Get repository details."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        repo = client.get_repository(repo_id)

        print_output(repo, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to get repository: {e}")


@repo.command("create")
@click.option("--project-id", "-p", required=True, help="Project ID")
@click.option("--name", "-n", required=True, help="Repository name")
@click.option("--description", "-d", help="Repository description")
@click.option("--visibility", default="private",
              type=click.Choice(["private", "public", "internal"]),
              help="Repository visibility")
@click.pass_context
def create_repo(ctx, project_id, name, description, visibility):
    """Create a new repository."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        repo = client.create_repository(
            project_id=project_id,
            name=name,
            description=description,
            visibility=visibility,
        )

        print_success("Repository created successfully!")
        print_output(repo, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to create repository: {e}")


# Build Commands
@cli.group()
def build():
    """Manage CodeArts builds."""
    pass


@build.command("list")
@click.option("--project-id", help="Filter by project ID")
@click.option("--status", help="Filter by status")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_builds(ctx, project_id, status, page, page_size):
    """List all builds."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        builds = client.list_builds(
            project_id=project_id,
            status=status,
            page=page,
            page_size=page_size,
        )

        print_output(builds, ctx.obj["output_format"])
        print_info(f"Total: {len(builds)} builds")

    except Exception as e:
        print_error(f"Failed to list builds: {e}")


@build.command("get")
@click.argument("build_id")
@click.pass_context
def get_build(ctx, build_id):
    """Get build details."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        build = client.get_build(build_id)

        print_output(build, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to get build: {e}")


@build.command("trigger")
@click.option("--project-id", "-p", required=True, help="Project ID")
@click.option("--branch", "-b", help="Branch name")
@click.option("--commit", "-c", help="Commit ID")
@click.option("--variables", "-v", multiple=True, help="Build variables (key=value)")
@click.pass_context
def trigger_build(ctx, project_id, branch, commit, variables):
    """Trigger a build."""
    config = ctx.obj["config"]

    try:
        # Parse variables
        vars_dict = parse_filter_args(variables)

        client = CodeArtsClient(config)
        build = client.trigger_build(
            project_id=project_id,
            branch=branch,
            commit_id=commit,
            variables=vars_dict,
        )

        print_success("Build triggered successfully!")
        print_output(build, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to trigger build: {e}")


@build.command("logs")
@click.argument("build_id")
@click.option("--output-file", "-o", type=click.Path(), help="Save logs to file")
@click.pass_context
def get_build_logs(ctx, build_id, output_file):
    """Get build logs."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        logs = client.get_build_logs(build_id)

        if output_file:
            with open(output_file, 'w') as f:
                f.write(logs)
            print_success(f"Logs saved to {output_file}")
        else:
            print(logs)

    except Exception as e:
        print_error(f"Failed to get build logs: {e}")


# Deployment Commands
@cli.group()
def deploy():
    """Manage CodeArts deployments."""
    pass


@deploy.command("list")
@click.option("--project-id", help="Filter by project ID")
@click.option("--environment", help="Filter by environment")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_deployments(ctx, project_id, environment, page, page_size):
    """List all deployments."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        deployments = client.list_deployments(
            project_id=project_id,
            environment=environment,
            page=page,
            page_size=page_size,
        )

        print_output(deployments, ctx.obj["output_format"])
        print_info(f"Total: {len(deployments)} deployments")

    except Exception as e:
        print_error(f"Failed to list deployments: {e}")


@deploy.command("create")
@click.option("--project-id", "-p", required=True, help="Project ID")
@click.option("--environment", "-e", required=True, help="Environment name")
@click.option("--version", "-v", required=True, help="Version to deploy")
@click.option("--config", "-c", type=click.Path(exists=True),
              help="Deployment configuration file (JSON)")
@click.pass_context
def create_deployment(ctx, project_id, environment, version, config):
    """Create a new deployment."""
    main_config = ctx.obj["config"]

    try:
        # Load deployment configuration from file if provided
        deploy_config = None
        if config:
            with open(config, 'r') as f:
                deploy_config = json.load(f)

        client = CodeArtsClient(main_config)
        deployment = client.create_deployment(
            project_id=project_id,
            environment=environment,
            version=version,
            config=deploy_config,
        )

        print_success("Deployment created successfully!")
        print_output(deployment, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to create deployment: {e}")


@deploy.command("status")
@click.argument("deployment_id")
@click.pass_context
def get_deployment_status(ctx, deployment_id):
    """Get deployment status."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        status = client.get_deployment_status(deployment_id)

        print_output(status, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to get deployment status: {e}")


# Environment Commands
@cli.group()
def environment():
    """Manage CodeArts environments."""
    pass


@environment.command("list")
@click.option("--project-id", help="Filter by project ID")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=20, help="Items per page")
@click.pass_context
def list_environments(ctx, project_id, page, page_size):
    """List all environments."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        environments = client.list_environments(
            project_id=project_id,
            page=page,
            page_size=page_size,
        )

        print_output(environments, ctx.obj["output_format"])
        print_info(f"Total: {len(environments)} environments")

    except Exception as e:
        print_error(f"Failed to list environments: {e}")


@environment.command("get")
@click.argument("environment_id")
@click.pass_context
def get_environment(ctx, environment_id):
    """Get environment details."""
    config = ctx.obj["config"]

    try:
        client = CodeArtsClient(config)
        environment = client.get_environment(environment_id)

        print_output(environment, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to get environment: {e}")


@environment.command("create")
@click.option("--project-id", "-p", required=True, help="Project ID")
@click.option("--name", "-n", required=True, help="Environment name")
@click.option("--variables", "-v", multiple=True, help="Environment variables (key=value)")
@click.pass_context
def create_environment(ctx, project_id, name, variables):
    """Create a new environment."""
    config = ctx.obj["config"]

    try:
        # Parse variables
        vars_dict = parse_filter_args(variables)

        client = CodeArtsClient(config)
        environment = client.create_environment(
            project_id=project_id,
            name=name,
            variables=vars_dict,
        )

        print_success("Environment created successfully!")
        print_output(environment, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"Failed to create environment: {e}")


# API Commands
@cli.group()
def api():
    """Direct API access commands."""
    pass


@api.command("request")
@click.argument("method", type=click.Choice(["GET", "POST", "PUT", "PATCH", "DELETE"]))
@click.argument("endpoint")
@click.option("--data", "-d", help="Request data (JSON)")
@click.option("--params", "-p", multiple=True, help="Query parameters (key=value)")
@click.pass_context
def api_request(ctx, method, endpoint, data, params):
    """Make a direct API request."""
    config = ctx.obj["config"]

    try:
        # Parse query parameters
        query_params = parse_filter_args(params) if params else None

        # Parse request data
        request_data = json.loads(data) if data else None

        client = CodeArtsClient(config)

        # Make request
        if method == "GET":
            response = client.client.get(endpoint, params=query_params)
        elif method == "POST":
            response = client.client.post(endpoint, json=request_data)
        elif method == "PUT":
            response = client.client.put(endpoint, json=request_data)
        elif method == "PATCH":
            response = client.client.patch(endpoint, json=request_data)
        elif method == "DELETE":
            response = client.client.delete(endpoint)

        # Handle response
        result = client._handle_response(response)
        print_output(result, ctx.obj["output_format"])

    except Exception as e:
        print_error(f"API request failed: {e}")


# Add agent and workflow groups to main CLI
cli.add_command(agent)
cli.add_command(workflow)

# Import and add interactive command
from codearts_cli.interactive import interactive
cli.add_command(interactive)


if __name__ == "__main__":
    cli()
