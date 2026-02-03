"""
CodeArts AI Agent Client

Integration with AI Agent API for intelligent code generation and project development.
Supports both custom API format and OpenAI-compatible format (e.g., GLM, Claude).
"""

import json
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict

import httpx


@dataclass
class AgentRequest:
    """AI Agent request data."""
    prompt: str
    context: Optional[Dict[str, Any]] = None
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


@dataclass
class AgentResponse:
    """AI Agent response data."""
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str
    metadata: Optional[Dict[str, Any]] = None


class AgentClient:
    """Client for interacting with AI Agent API."""

    def __init__(
        self,
        api_key: str,
        api_endpoint: str = "https://api.codearts.example.com/agent",
        model: str = "codearts-agent-v1",
        timeout: int = 120,
        use_openai_format: bool = False,
    ):
        """Initialize Agent client.

        Args:
            api_key: API key for authentication
            api_endpoint: API endpoint URL
            model: Default model to use
            timeout: Request timeout in seconds
            use_openai_format: Use OpenAI-compatible API format (e.g., for GLM, Claude)
        """
        self.api_key = api_key
        self.api_endpoint = api_endpoint.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.use_openai_format = use_openai_format

        # For GLM/OpenAI-compatible APIs, base_url is the parent path
        if use_openai_format:
            base_url = "/".join(self.api_endpoint.split("/")[:-1])
        else:
            base_url = self.api_endpoint

        self._client = httpx.Client(
            base_url=base_url,
            timeout=self.timeout,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "CodeArts-Agent-Client/1.0",
            },
        )

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> AgentResponse:
        """Generate text using AI Agent.

        Args:
            prompt: Input prompt
            context: Additional context for generation
            model: Model to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            AgentResponse object
        """
        if self.use_openai_format:
            return self._generate_openai(prompt, context, model, temperature, max_tokens)
        else:
            return self._generate_custom(prompt, context, model, temperature, max_tokens)

    def _generate_custom(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]],
        model: Optional[str],
        temperature: float,
        max_tokens: Optional[int],
    ) -> AgentResponse:
        """Generate using custom API format."""
        request_data = {
            "prompt": prompt,
            "model": model or self.model,
            "temperature": temperature,
        }

        if context:
            request_data["context"] = context

        if max_tokens:
            request_data["max_tokens"] = max_tokens

        response = self._client.post("/generate", json=request_data)
        response.raise_for_status()

        data = response.json()
        return AgentResponse(
            content=data["content"],
            model=data["model"],
            usage=data.get("usage", {}),
            finish_reason=data.get("finish_reason", "stop"),
            metadata=data.get("metadata"),
        )

    def _generate_openai(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]],
        model: Optional[str],
        temperature: float,
        max_tokens: Optional[int],
    ) -> AgentResponse:
        """Generate using OpenAI-compatible API format (GLM, Claude, etc.)."""
        messages = [{"role": "user", "content": prompt}]

        if context:
            system_msg = json.dumps(context, ensure_ascii=False)
            messages.insert(0, {"role": "system", "content": f"Context: {system_msg}"})

        request_data = {
            "model": model or self.model,
            "messages": messages,
            "temperature": temperature,
        }

        if max_tokens:
            request_data["max_tokens"] = max_tokens

        # Get the endpoint path (last part after /)
        endpoint_path = self.api_endpoint.split("/")[-1]

        response = self._client.post(endpoint_path, json=request_data)
        response.raise_for_status()

        data = response.json()

        # Parse OpenAI-style response
        choice = data.get("choices", [{}])[0]
        message = choice.get("message", {})
        content = message.get("content", "")

        usage = data.get("usage", {})
        parsed_usage = {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0),
        }

        return AgentResponse(
            content=content,
            model=data.get("model", model or self.model),
            usage=parsed_usage,
            finish_reason=choice.get("finish_reason", "stop"),
            metadata=data.get("metadata"),
        )

    def generate_code(
        self,
        description: str,
        language: str = "python",
        context: Optional[Dict[str, Any]] = None,
        include_tests: bool = True,
    ) -> Dict[str, str]:
        """Generate code based on description.

        Args:
            description: Code description
            language: Programming language
            context: Additional context
            include_tests: Whether to generate tests

        Returns:
            Dictionary with generated code files
        """
        prompt = self._build_code_prompt(description, language, include_tests)

        response = self.generate(prompt, context=context)

        # Parse generated code
        return self._parse_code_response(response.content, language)

    def generate_project(
        self,
        project_description: str,
        project_type: str = "python",
        features: List[str] = None,
    ) -> Dict[str, Any]:
        """Generate a complete project structure.

        Args:
            project_description: Project description
            project_type: Project type (python, javascript, etc.)
            features: List of features to include

        Returns:
            Dictionary with project structure and files
        """
        prompt = self._build_project_prompt(project_description, project_type, features)

        response = self.generate(prompt, max_tokens=4000)

        return self._parse_project_response(response.content)

    def review_code(
        self,
        code: str,
        language: str = "python",
        review_type: str = "general",
    ) -> Dict[str, Any]:
        """Review code and provide suggestions.

        Args:
            code: Code to review
            language: Programming language
            review_type: Type of review (general, security, performance, style)

        Returns:
            Dictionary with review results
        """
        prompt = self._build_review_prompt(code, language, review_type)

        response = self.generate(prompt)

        return self._parse_review_response(response.content)

    def refactor_code(
        self,
        code: str,
        language: str = "python",
        refactoring_type: str = "general",
    ) -> Dict[str, str]:
        """Refactor code.

        Args:
            code: Code to refactor
            language: Programming language
            refactoring_type: Type of refactoring (general, optimization, modernization)

        Returns:
            Dictionary with refactored code
        """
        prompt = self._build_refactor_prompt(code, language, refactoring_type)

        response = self.generate(prompt)

        return self._parse_refactor_response(response.content)

    def generate_documentation(
        self,
        code: str,
        doc_type: str = "docstring",
        language: str = "python",
    ) -> str:
        """Generate documentation for code.

        Args:
            code: Code to document
            doc_type: Type of documentation (docstring, readme, api)
            language: Programming language

        Returns:
            Generated documentation
        """
        prompt = self._build_documentation_prompt(code, doc_type, language)

        response = self.generate(prompt)

        return response.content

    def generate_tests(
        self,
        code: str,
        test_framework: str = "pytest",
        language: str = "python",
    ) -> str:
        """Generate tests for code.

        Args:
            code: Code to test
            test_framework: Test framework to use
            language: Programming language

        Returns:
            Generated test code
        """
        prompt = self._build_test_prompt(code, test_framework, language)

        response = self.generate(prompt)

        return response.content

    def explain_code(
        self,
        code: str,
        language: str = "python",
        detail_level: str = "medium",
    ) -> str:
        """Explain code.

        Args:
            code: Code to explain
            language: Programming language
            detail_level: Level of detail (low, medium, high)

        Returns:
            Code explanation
        """
        prompt = self._build_explain_prompt(code, language, detail_level)

        response = self.generate(prompt)

        return response.content

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
    ) -> AgentResponse:
        """Chat with AI Agent.

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use
            temperature: Sampling temperature

        Returns:
            AgentResponse object
        """
        if self.use_openai_format:
            request_data = {
                "model": model or self.model,
                "messages": messages,
                "temperature": temperature,
            }
            endpoint_path = self.api_endpoint.split("/")[-1]
            response = self._client.post(endpoint_path, json=request_data)
        else:
            request_data = {
                "messages": messages,
                "model": model or self.model,
                "temperature": temperature,
            }
            response = self._client.post("/chat", json=request_data)

        response.raise_for_status()
        data = response.json()

        if self.use_openai_format:
            choice = data.get("choices", [{}])[0]
            message = choice.get("message", {})
            content = message.get("content", "")
            usage = data.get("usage", {})
            parsed_usage = {
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            }
            return AgentResponse(
                content=content,
                model=data.get("model", model or self.model),
                usage=parsed_usage,
                finish_reason=choice.get("finish_reason", "stop"),
            )
        else:
            return AgentResponse(
                content=data["content"],
                model=data["model"],
                usage=data.get("usage", {}),
                finish_reason=data.get("finish_reason", "stop"),
            )

    def _build_code_prompt(
        self,
        description: str,
        language: str,
        include_tests: bool,
    ) -> str:
        """Build prompt for code generation."""
        prompt = f"""Generate {language} code for the following:

{description}

Requirements:
- Write clean, production-ready code
- Follow best practices and conventions
- Include proper error handling
- Add type hints where applicable
"""

        if include_tests:
            prompt += "- Write comprehensive unit tests\n"

        prompt += "\nProvide code in a clear, well-formatted manner."

        return prompt

    def _build_project_prompt(
        self,
        description: str,
        project_type: str,
        features: List[str],
    ) -> str:
        """Build prompt for project generation."""
        prompt = f"""Generate a complete {project_type} project with the following:

Description: {description}

"""

        if features:
            prompt += f"Features to include:\n"
            for feature in features:
                prompt += f"- {feature}\n"

        prompt += """
Requirements:
- Create a well-structured project layout
- Include all necessary configuration files
- Provide setup and installation instructions
- Add example usage
- Write comprehensive documentation
- Include tests where appropriate

Provide project structure and file contents in a clear format.
"""

        return prompt

    def _build_review_prompt(
        self,
        code: str,
        language: str,
        review_type: str,
    ) -> str:
        """Build prompt for code review."""
        prompt = f"""Review the following {language} code:

```{language}
{code}
```

Review type: {review_type}

Provide:
1. Overall assessment
2. Specific issues found
3. Suggestions for improvement
4. Best practices recommendations
5. Security considerations (if applicable)
"""

        return prompt

    def _build_refactor_prompt(
        self,
        code: str,
        language: str,
        refactoring_type: str,
    ) -> str:
        """Build prompt for code refactoring."""
        prompt = f"""Refactor the following {language} code:

```{language}
{code}
```

Refactoring type: {refactoring_type}

Focus on:
- Code readability and maintainability
- Performance optimization
- Modern language features
- Removing code smells
- Improving structure and organization

Provide refactored code with explanations of changes made.
"""

        return prompt

    def _build_documentation_prompt(
        self,
        code: str,
        doc_type: str,
        language: str,
    ) -> str:
        """Build prompt for documentation generation."""
        prompt = f"""Generate {doc_type} documentation for the following {language} code:

```{language}
{code}
```

Provide clear, comprehensive documentation that explains:
- Purpose and functionality
- Parameters and return values
- Usage examples
- Important notes and considerations
"""

        return prompt

    def _build_test_prompt(
        self,
        code: str,
        test_framework: str,
        language: str,
    ) -> str:
        """Build prompt for test generation."""
        prompt = f"""Generate comprehensive tests using {test_framework} for the following {language} code:

```{language}
{code}
```

Include:
- Unit tests for all functions/methods
- Edge case testing
- Error handling tests
- Integration tests where applicable
- Clear test names and descriptions
"""

        return prompt

    def _build_explain_prompt(
        self,
        code: str,
        language: str,
        detail_level: str,
    ) -> str:
        """Build prompt for code explanation."""
        prompt = f"""Explain the following {language} code at {detail_level} detail level:

```{language}
{code}
```

Provide:
- Overall purpose and functionality
- Step-by-step breakdown
- Key concepts and patterns used
- Important considerations
"""

        return prompt

    def _parse_code_response(self, content: str, language: str) -> Dict[str, str]:
        """Parse code generation response."""
        files = {}
        current_file = None
        current_code = []

        for line in content.split('\n'):
            if line.startswith('```') and language in line:
                continue
            elif line.startswith('```'):
                if current_file:
                    files[current_file] = '\n'.join(current_code)
                    current_code = []
                    current_file = None
            elif line.startswith('# File:') or line.startswith('// File:'):
                if current_file:
                    files[current_file] = '\n'.join(current_code)
                current_file = line.split(':', 1)[1].strip()
                current_code = []
            else:
                if current_file:
                    current_code.append(line)

        if current_file and current_code:
            files[current_file] = '\n'.join(current_code)

        return files

    def _parse_project_response(self, content: str) -> Dict[str, Any]:
        """Parse project generation response."""
        structure = {}
        files = {}

        lines = content.split('\n')
        current_path = []
        current_file = None
        current_content = []

        for line in lines:
            if line.startswith('```'):
                if current_file:
                    files[current_file] = '\n'.join(current_content)
                    current_content = []
                continue
            elif line.startswith('# ') or line.startswith('## '):
                if 'File:' in line:
                    if current_file:
                        files[current_file] = '\n'.join(current_content)
                    current_file = line.split('File:', 1)[1].strip()
                    current_content = []

        if current_file and current_content:
            files[current_file] = '\n'.join(current_content)

        return {
            "structure": structure,
            "files": files,
        }

    def _parse_review_response(self, content: str) -> Dict[str, Any]:
        """Parse code review response."""
        review = {
            "overall": "",
            "issues": [],
            "suggestions": [],
            "best_practices": [],
            "security": [],
        }

        current_section = None

        for line in content.split('\n'):
            if line.lower().startswith('overall'):
                current_section = "overall"
            elif line.lower().startswith('issues'):
                current_section = "issues"
            elif line.lower().startswith('suggestions'):
                current_section = "suggestions"
            elif line.lower().startswith('best practices'):
                current_section = "best_practices"
            elif line.lower().startswith('security'):
                current_section = "security"
            elif line.startswith('-') and current_section:
                if current_section in ["issues", "suggestions", "best_practices", "security"]:
                    review[current_section].append(line[1:].strip())
            elif current_section == "overall" and line.strip():
                review[current_section] += line + "\n"

        return review

    def _parse_refactor_response(self, content: str) -> Dict[str, str]:
        """Parse refactoring response."""
        result = {
            "original": "",
            "refactored": "",
            "explanation": "",
        }

        current_section = None

        for line in content.split('\n'):
            if line.lower().startswith('original'):
                current_section = "original"
            elif line.lower().startswith('refactored'):
                current_section = "refactored"
            elif line.lower().startswith('explanation'):
                current_section = "explanation"
            elif line.startswith('```'):
                continue
            elif current_section:
                result[current_section] += line + "\n"

        return result

    def close(self) -> None:
        """Close HTTP client."""
        if self._client:
            self._client.close()
            self._client = None

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
