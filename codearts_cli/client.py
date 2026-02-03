"""
CodeArts API Client

Core client for interacting with CodeArts platform APIs.
"""

import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta

import httpx

from codearts_cli.config import Config
from codearts_cli.exceptions import (
    APIError,
    AuthenticationError,
    RateLimitError,
    ResourceNotFoundError,
)


class CodeArtsClient:
    """CodeArts API client for making requests to the platform."""

    def __init__(self, config: Config = None):
        """Initialize the CodeArts client.

        Args:
            config: Configuration object. If None, will load from default location.
        """
        if config is None:
            from codearts_cli.config import ConfigManager
            config_manager = ConfigManager()
            self.config = config_manager.load_config()
        else:
            self.config = config

        self._client = None
        self._token_expiry = None

    @property
    def client(self) -> httpx.Client:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.Client(
                base_url=self.config.api_endpoint,
                timeout=self.config.timeout,
                verify=self.config.verify_ssl,
                headers=self._get_default_headers(),
            )
        return self._client

    def _get_default_headers(self) -> Dict[str, str]:
        """Get default HTTP headers."""
        headers = {
            "Content-Type": "application/json",
            "User-Agent": f"CodeArts-CLI/{self.config.__class__.__module__}",
        }

        if self.config.access_token:
            headers["Authorization"] = f"Bearer {self.config.access_token}"

        return headers

    def _handle_response(self, response: httpx.Response) -> Dict[str, Any]:
        """Handle API response and check for errors.

        Args:
            response: HTTP response object

        Returns:
            Parsed JSON response

        Raises:
            APIError: If the request failed
            AuthenticationError: If authentication failed
            RateLimitError: If rate limit exceeded
            ResourceNotFoundError: If resource not found
        """
        try:
            data = response.json()
        except json.JSONDecodeError:
            data = {"message": response.text}

        if response.status_code == 200:
            return data
        elif response.status_code == 201:
            return data
        elif response.status_code == 204:
            return {}
        elif response.status_code == 401:
            raise AuthenticationError("Authentication failed. Please check your credentials.")
        elif response.status_code == 403:
            raise AuthenticationError("Access forbidden. You don't have permission for this action.")
        elif response.status_code == 404:
            raise ResourceNotFoundError("Requested resource not found.")
        elif response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                "Rate limit exceeded. Please try again later.",
                retry_after=int(retry_after) if retry_after else None,
            )
        elif response.status_code >= 400:
            raise APIError(
                f"API request failed: {data.get('message', 'Unknown error')}",
                status_code=response.status_code,
                response=data,
            )
        else:
            raise APIError(
                f"Unexpected response status: {response.status_code}",
                status_code=response.status_code,
                response=data,
            )

    def _ensure_authenticated(self) -> None:
        """Ensure client is authenticated, refresh token if needed."""
        if not self.config.access_token:
            raise AuthenticationError("No access token available. Please authenticate first.")

        if self._token_expiry and datetime.now() >= self._token_expiry:
            self._refresh_token()

    def _refresh_token(self) -> None:
        """Refresh the access token using refresh token."""
        if not self.config.refresh_token:
            raise AuthenticationError("No refresh token available. Please re-authenticate.")

        try:
            response = self.client.post(
                "/auth/refresh",
                json={"refresh_token": self.config.refresh_token},
            )
            data = self._handle_response(response)

            self.config.access_token = data["access_token"]
            self.config.refresh_token = data.get("refresh_token", self.config.refresh_token)

            # Set token expiry (default 1 hour)
            expires_in = data.get("expires_in", 3600)
            self._token_expiry = datetime.now() + timedelta(seconds=expires_in)

            # Update headers
            self.client.headers["Authorization"] = f"Bearer {self.config.access_token}"

        except Exception as e:
            raise AuthenticationError(f"Failed to refresh token: {str(e)}")

    def authenticate(self, api_key: str = None, api_secret: str = None) -> Dict[str, Any]:
        """Authenticate with the CodeArts API.

        Args:
            api_key: API key (uses config if not provided)
            api_secret: API secret (uses config if not provided)

        Returns:
            Authentication response with tokens
        """
        key = api_key or self.config.api_key
        secret = api_secret or self.config.api_secret

        if not key or not secret:
            raise AuthenticationError("API key and secret are required for authentication.")

        try:
            response = self.client.post(
                "/auth/token",
                json={"api_key": key, "api_secret": secret},
            )
            data = self._handle_response(response)

            self.config.access_token = data["access_token"]
            self.config.refresh_token = data["refresh_token"]

            # Set token expiry
            expires_in = data.get("expires_in", 3600)
            self._token_expiry = datetime.now() + timedelta(seconds=expires_in)

            # Update headers
            self.client.headers["Authorization"] = f"Bearer {self.config.access_token}"

            return data

        except AuthenticationError:
            raise
        except Exception as e:
            raise AuthenticationError(f"Authentication failed: {str(e)}")

    # Project Management APIs
    def list_projects(self, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """List all projects.

        Args:
            page: Page number
            page_size: Number of items per page

        Returns:
            List of projects
        """
        self._ensure_authenticated()

        response = self.client.get(
            "/projects",
            params={"page": page, "page_size": page_size},
        )
        data = self._handle_response(response)
        return data.get("items", [])

    def get_project(self, project_id: str) -> Dict[str, Any]:
        """Get project details.

        Args:
            project_id: Project ID

        Returns:
            Project details
        """
        self._ensure_authenticated()

        response = self.client.get(f"/projects/{project_id}")
        return self._handle_response(response)

    def create_project(
        self,
        name: str,
        description: str = None,
        visibility: str = "private",
    ) -> Dict[str, Any]:
        """Create a new project.

        Args:
            name: Project name
            description: Project description
            visibility: Project visibility (private, public, internal)

        Returns:
            Created project details
        """
        self._ensure_authenticated()

        payload = {"name": name, "visibility": visibility}
        if description:
            payload["description"] = description

        response = self.client.post("/projects", json=payload)
        return self._handle_response(response)

    def update_project(
        self,
        project_id: str,
        name: str = None,
        description: str = None,
        visibility: str = None,
    ) -> Dict[str, Any]:
        """Update project details.

        Args:
            project_id: Project ID
            name: New project name
            description: New project description
            visibility: New project visibility

        Returns:
            Updated project details
        """
        self._ensure_authenticated()

        payload = {}
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        if visibility is not None:
            payload["visibility"] = visibility

        response = self.client.patch(f"/projects/{project_id}", json=payload)
        return self._handle_response(response)

    def delete_project(self, project_id: str) -> None:
        """Delete a project.

        Args:
            project_id: Project ID
        """
        self._ensure_authenticated()

        response = self.client.delete(f"/projects/{project_id}")
        self._handle_response(response)

    # Pipeline Management APIs
    def list_pipelines(
        self,
        project_id: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """List all pipelines.

        Args:
            project_id: Filter by project ID
            page: Page number
            page_size: Number of items per page

        Returns:
            List of pipelines
        """
        self._ensure_authenticated()

        params = {"page": page, "page_size": page_size}
        if project_id:
            params["project_id"] = project_id

        response = self.client.get("/pipelines", params=params)
        data = self._handle_response(response)
        return data.get("items", [])

    def get_pipeline(self, pipeline_id: str) -> Dict[str, Any]:
        """Get pipeline details.

        Args:
            pipeline_id: Pipeline ID

        Returns:
            Pipeline details
        """
        self._ensure_authenticated()

        response = self.client.get(f"/pipelines/{pipeline_id}")
        return self._handle_response(response)

    def create_pipeline(
        self,
        project_id: str,
        name: str,
        config: Dict[str, Any],
        description: str = None,
    ) -> Dict[str, Any]:
        """Create a new pipeline.

        Args:
            project_id: Project ID
            name: Pipeline name
            config: Pipeline configuration
            description: Pipeline description

        Returns:
            Created pipeline details
        """
        self._ensure_authenticated()

        payload = {
            "project_id": project_id,
            "name": name,
            "config": config,
        }
        if description:
            payload["description"] = description

        response = self.client.post("/pipelines", json=payload)
        return self._handle_response(response)

    def run_pipeline(self, pipeline_id: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """Run a pipeline.

        Args:
            pipeline_id: Pipeline ID
            variables: Pipeline variables

        Returns:
            Pipeline run details
        """
        self._ensure_authenticated()

        payload = {}
        if variables:
            payload["variables"] = variables

        response = self.client.post(f"/pipelines/{pipeline_id}/run", json=payload)
        return self._handle_response(response)

    def get_pipeline_run(self, run_id: str) -> Dict[str, Any]:
        """Get pipeline run details.

        Args:
            run_id: Pipeline run ID

        Returns:
            Pipeline run details
        """
        self._ensure_authenticated()

        response = self.client.get(f"/pipeline-runs/{run_id}")
        return self._handle_response(response)

    def list_pipeline_runs(
        self,
        pipeline_id: str = None,
        status: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """List pipeline runs.

        Args:
            pipeline_id: Filter by pipeline ID
            status: Filter by status
            page: Page number
            page_size: Number of items per page

        Returns:
            List of pipeline runs
        """
        self._ensure_authenticated()

        params = {"page": page, "page_size": page_size}
        if pipeline_id:
            params["pipeline_id"] = pipeline_id
        if status:
            params["status"] = status

        response = self.client.get("/pipeline-runs", params=params)
        data = self._handle_response(response)
        return data.get("items", [])

    # Repository Management APIs
    def list_repositories(
        self,
        project_id: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """List all repositories.

        Args:
            project_id: Filter by project ID
            page: Page number
            page_size: Number of items per page

        Returns:
            List of repositories
        """
        self._ensure_authenticated()

        params = {"page": page, "page_size": page_size}
        if project_id:
            params["project_id"] = project_id

        response = self.client.get("/repositories", params=params)
        data = self._handle_response(response)
        return data.get("items", [])

    def get_repository(self, repo_id: str) -> Dict[str, Any]:
        """Get repository details.

        Args:
            repo_id: Repository ID

        Returns:
            Repository details
        """
        self._ensure_authenticated()

        response = self.client.get(f"/repositories/{repo_id}")
        return self._handle_response(response)

    def create_repository(
        self,
        project_id: str,
        name: str,
        description: str = None,
        visibility: str = "private",
    ) -> Dict[str, Any]:
        """Create a new repository.

        Args:
            project_id: Project ID
            name: Repository name
            description: Repository description
            visibility: Repository visibility

        Returns:
            Created repository details
        """
        self._ensure_authenticated()

        payload = {
            "project_id": project_id,
            "name": name,
            "visibility": visibility,
        }
        if description:
            payload["description"] = description

        response = self.client.post("/repositories", json=payload)
        return self._handle_response(response)

    # Build Management APIs
    def list_builds(
        self,
        project_id: str = None,
        status: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """List all builds.

        Args:
            project_id: Filter by project ID
            status: Filter by status
            page: Page number
            page_size: Number of items per page

        Returns:
            List of builds
        """
        self._ensure_authenticated()

        params = {"page": page, "page_size": page_size}
        if project_id:
            params["project_id"] = project_id
        if status:
            params["status"] = status

        response = self.client.get("/builds", params=params)
        data = self._handle_response(response)
        return data.get("items", [])

    def get_build(self, build_id: str) -> Dict[str, Any]:
        """Get build details.

        Args:
            build_id: Build ID

        Returns:
            Build details
        """
        self._ensure_authenticated()

        response = self.client.get(f"/builds/{build_id}")
        return self._handle_response(response)

    def trigger_build(
        self,
        project_id: str,
        branch: str = None,
        commit_id: str = None,
        variables: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Trigger a build.

        Args:
            project_id: Project ID
            branch: Branch name
            commit_id: Commit ID
            variables: Build variables

        Returns:
            Build details
        """
        self._ensure_authenticated()

        payload = {"project_id": project_id}
        if branch:
            payload["branch"] = branch
        if commit_id:
            payload["commit_id"] = commit_id
        if variables:
            payload["variables"] = variables

        response = self.client.post("/builds", json=payload)
        return self._handle_response(response)

    def get_build_logs(self, build_id: str) -> str:
        """Get build logs.

        Args:
            build_id: Build ID

        Returns:
            Build logs
        """
        self._ensure_authenticated()

        response = self.client.get(f"/builds/{build_id}/logs")
        data = self._handle_response(response)
        return data.get("logs", "")

    # Deployment Management APIs
    def list_deployments(
        self,
        project_id: str = None,
        environment: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """List all deployments.

        Args:
            project_id: Filter by project ID
            environment: Filter by environment
            page: Page number
            page_size: Number of items per page

        Returns:
            List of deployments
        """
        self._ensure_authenticated()

        params = {"page": page, "page_size": page_size}
        if project_id:
            params["project_id"] = project_id
        if environment:
            params["environment"] = environment

        response = self.client.get("/deployments", params=params)
        data = self._handle_response(response)
        return data.get("items", [])

    def create_deployment(
        self,
        project_id: str,
        environment: str,
        version: str,
        config: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Create a new deployment.

        Args:
            project_id: Project ID
            environment: Environment name
            version: Version to deploy
            config: Deployment configuration

        Returns:
            Created deployment details
        """
        self._ensure_authenticated()

        payload = {
            "project_id": project_id,
            "environment": environment,
            "version": version,
        }
        if config:
            payload["config"] = config

        response = self.client.post("/deployments", json=payload)
        return self._handle_response(response)

    def get_deployment_status(self, deployment_id: str) -> Dict[str, Any]:
        """Get deployment status.

        Args:
            deployment_id: Deployment ID

        Returns:
            Deployment status
        """
        self._ensure_authenticated()

        response = self.client.get(f"/deployments/{deployment_id}/status")
        return self._handle_response(response)

    # Environment Management APIs
    def list_environments(
        self,
        project_id: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """List all environments.

        Args:
            project_id: Filter by project ID
            page: Page number
            page_size: Number of items per page

        Returns:
            List of environments
        """
        self._ensure_authenticated()

        params = {"page": page, "page_size": page_size}
        if project_id:
            params["project_id"] = project_id

        response = self.client.get("/environments", params=params)
        data = self._handle_response(response)
        return data.get("items", [])

    def get_environment(self, environment_id: str) -> Dict[str, Any]:
        """Get environment details.

        Args:
            environment_id: Environment ID

        Returns:
            Environment details
        """
        self._ensure_authenticated()

        response = self.client.get(f"/environments/{environment_id}")
        return self._handle_response(response)

    def create_environment(
        self,
        project_id: str,
        name: str,
        variables: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Create a new environment.

        Args:
            project_id: Project ID
            name: Environment name
            variables: Environment variables

        Returns:
            Created environment details
        """
        self._ensure_authenticated()

        payload = {
            "project_id": project_id,
            "name": name,
        }
        if variables:
            payload["variables"] = variables

        response = self.client.post("/environments", json=payload)
        return self._handle_response(response)

    def close(self) -> None:
        """Close the HTTP client."""
        if self._client:
            self._client.close()
            self._client = None

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
