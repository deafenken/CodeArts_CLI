"""
CodeArts AI Agent Workflow

Implementing project development workflows inspired by Claude and OpenCode.
"""

import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import dataclass, asdict

from codearts_cli.agent_client import AgentClient


@dataclass
class ProjectContext:
    """Project context for AI Agent."""
    project_name: str
    project_type: str
    description: str
    tech_stack: List[str]
    features: List[str]
    existing_files: Optional[Dict[str, str]] = None


@dataclass
class DevelopmentTask:
    """Development task for AI Agent."""
    task_id: str
    description: str
    task_type: str  # create, modify, refactor, test, document
    priority: str  # high, medium, low
    status: str = "pending"
    dependencies: List[str] = None
    files: List[str] = None


class AgentWorkflow:
    """AI Agent workflow for project development."""

    def __init__(self, client: AgentClient):
        """Initialize workflow with agent client.

        Args:
            client: AgentClient instance
        """
        self.client = client
        self.conversation_history: List[Dict[str, str]] = []
        self.project_context: Optional[ProjectContext] = None
        self.tasks: List[DevelopmentTask] = []

    def initialize_project(
        self,
        project_name: str,
        project_type: str,
        description: str,
        tech_stack: List[str],
        features: List[str],
    ) -> ProjectContext:
        """Initialize project context.

        Args:
            project_name: Name of the project
            project_type: Type of project (web, cli, library, etc.)
            description: Project description
            tech_stack: Technologies to use
            features: Features to implement

        Returns:
            ProjectContext object
        """
        self.project_context = ProjectContext(
            project_name=project_name,
            project_type=project_type,
            description=description,
            tech_stack=tech_stack,
            features=features,
        )

        # Generate initial project plan
        self._generate_project_plan()

        return self.project_context

    def _generate_project_plan(self) -> None:
        """Generate initial project plan using AI."""
        if not self.project_context:
            return

        prompt = f"""Generate a comprehensive development plan for the following project:

Project Name: {self.project_context.project_name}
Project Type: {self.project_context.project_type}
Description: {self.project_context.description}
Tech Stack: {', '.join(self.project_context.tech_stack)}
Features: {', '.join(self.project_context.features)}

Provide:
1. Project structure
2. Key components and their responsibilities
3. Development tasks with priorities
4. Dependencies between tasks
5. Recommended approach and best practices
"""

        response = self.client.generate(prompt)
        self._parse_generation_plan(response.content)

    def _parse_generation_plan(self, content: str) -> None:
        """Parse generated project plan into tasks."""
        # Simple parsing - in production, use more sophisticated parsing
        lines = content.split('\n')
        current_section = None

        for line in lines:
            if 'Tasks:' in line or 'Development Tasks:' in line:
                current_section = 'tasks'
            elif line.startswith('-') and current_section == 'tasks':
                # Extract task information
                task_desc = line[1:].strip()
                task = DevelopmentTask(
                    task_id=f"task_{len(self.tasks) + 1}",
                    description=task_desc,
                    task_type="create",
                    priority="medium",
                )
                self.tasks.append(task)

    def create_new_file(
        self,
        file_path: str,
        description: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Create a new file using AI.

        Args:
            file_path: Path to the file
            description: Description of what the file should contain
            context: Additional context

        Returns:
            Generated file content
        """
        prompt = f"""Create a new file: {file_path}

Description: {description}
"""

        if self.project_context:
            prompt += f"""
Project Context:
- Project Name: {self.project_context.project_name}
- Project Type: {self.project_context.project_type}
- Tech Stack: {', '.join(self.project_context.tech_stack)}
"""

        if context:
            prompt += f"\nAdditional Context: {json.dumps(context, indent=2)}"

        response = self.client.generate(prompt)
        return response.content

    def modify_file(
        self,
        file_path: str,
        current_content: str,
        modification_request: str,
    ) -> str:
        """Modify an existing file using AI.

        Args:
            file_path: Path to the file
            current_content: Current file content
            modification_request: Description of modifications needed

        Returns:
            Modified file content
        """
        prompt = f"""Modify the following file: {file_path}

Current Content:
```
{current_content}
```

Modification Request:
{modification_request}
"""

        response = self.client.generate(prompt)
        return response.content

    def refactor_code(
        self,
        file_path: str,
        current_content: str,
        refactoring_goal: str,
    ) -> Dict[str, Any]:
        """Refactor code using AI.

        Args:
            file_path: Path to the file
            current_content: Current file content
            refactoring_goal: Goal of refactoring

        Returns:
            Dictionary with refactored code and explanation
        """
        prompt = f"""Refactor the following code in {file_path}:

Current Code:
```
{current_content}
```

Refactoring Goal:
{refactoring_goal}

Provide:
1. Refactored code
2. Explanation of changes
3. Benefits of the refactoring
"""

        response = self.client.generate(prompt)

        # Parse response
        return self._parse_refactoring_response(response.content)

    def _parse_refactoring_response(self, content: str) -> Dict[str, Any]:
        """Parse refactoring response."""
        result = {
            "refactored_code": "",
            "explanation": "",
            "benefits": [],
        }

        current_section = None
        for line in content.split('\n'):
            if 'Refactored Code:' in line or 'Code:' in line:
                current_section = 'code'
            elif 'Explanation:' in line:
                current_section = 'explanation'
            elif 'Benefits:' in line:
                current_section = 'benefits'
            elif line.startswith('```'):
                continue
            elif current_section == 'code':
                result['refactored_code'] += line + '\n'
            elif current_section == 'explanation':
                result['explanation'] += line + '\n'
            elif current_section == 'benefits' and line.startswith('-'):
                result['benefits'].append(line[1:].strip())

        return result

    def generate_tests(
        self,
        file_path: str,
        code_content: str,
        test_framework: str = "pytest",
    ) -> str:
        """Generate tests for code.

        Args:
            file_path: Path to the file
            code_content: Code to test
            test_framework: Test framework to use

        Returns:
            Generated test code
        """
        prompt = f"""Generate comprehensive tests using {test_framework} for the following code:

File: {file_path}

Code:
```
{code_content}
```

Requirements:
- Write unit tests for all functions/methods
- Include edge case testing
- Test error handling
- Use appropriate assertions
- Follow testing best practices
"""

        response = self.client.generate(prompt)
        return response.content

    def debug_code(
        self,
        file_path: str,
        code_content: str,
        error_message: str,
    ) -> Dict[str, Any]:
        """Debug code using AI.

        Args:
            file_path: Path to the file
            code_content: Code with error
            error_message: Error message

        Returns:
            Dictionary with debugging information
        """
        prompt = f"""Debug the following code:

File: {file_path}

Code:
```
{code_content}
```

Error:
{error_message}

Provide:
1. Root cause analysis
2. Fixed code
3. Explanation of the fix
4. Prevention suggestions
"""

        response = self.client.generate(prompt)

        return self._parse_debug_response(response.content)

    def _parse_debug_response(self, content: str) -> Dict[str, Any]:
        """Parse debugging response."""
        result = {
            "root_cause": "",
            "fixed_code": "",
            "explanation": "",
            "prevention": [],
        }

        current_section = None
        for line in content.split('\n'):
            if 'Root Cause:' in line:
                current_section = 'root_cause'
            elif 'Fixed Code:' in line:
                current_section = 'fixed_code'
            elif 'Explanation:' in line:
                current_section = 'explanation'
            elif 'Prevention:' in line:
                current_section = 'prevention'
            elif line.startswith('```'):
                continue
            elif current_section in ['root_cause', 'explanation']:
                result[current_section] += line + '\n'
            elif current_section == 'fixed_code':
                result['fixed_code'] += line + '\n'
            elif current_section == 'prevention' and line.startswith('-'):
                result['prevention'].append(line[1:].strip())

        return result

    def review_pull_request(
        self,
        files: Dict[str, str],
        pr_description: str,
    ) -> Dict[str, Any]:
        """Review a pull request.

        Args:
            files: Dictionary of file paths and their content
            pr_description: Pull request description

        Returns:
            Dictionary with review results
        """
        prompt = f"""Review the following pull request:

Description:
{pr_description}

Files changed:
"""

        for file_path, content in files.items():
            prompt += f"\n### {file_path}\n```\n{content}\n```\n"

        prompt += """
Provide:
1. Overall assessment
2. Code quality issues
3. Security concerns
4. Performance considerations
5. Suggestions for improvement
6. Approval recommendation (approve, request changes, comment)
"""

        response = self.client.generate(prompt)
        return self._parse_pr_review_response(response.content)

    def _parse_pr_review_response(self, content: str) -> Dict[str, Any]:
        """Parse PR review response."""
        review = {
            "overall_assessment": "",
            "issues": [],
            "security_concerns": [],
            "performance_considerations": [],
            "suggestions": [],
            "recommendation": "comment",
        }

        current_section = None
        for line in content.split('\n'):
            if 'Overall Assessment:' in line:
                current_section = 'overall_assessment'
            elif 'Issues:' in line:
                current_section = 'issues'
            elif 'Security Concerns:' in line:
                current_section = 'security'
            elif 'Performance:' in line:
                current_section = 'performance'
            elif 'Suggestions:' in line:
                current_section = 'suggestions'
            elif 'Recommendation:' in line:
                current_section = 'recommendation'
            elif line.startswith('-') and current_section in ['issues', 'security', 'performance', 'suggestions']:
                section_map = {
                    'issues': 'issues',
                    'security': 'security_concerns',
                    'performance': 'performance_considerations',
                    'suggestions': 'suggestions',
                }
                review[section_map[current_section]].append(line[1:].strip())
            elif current_section == 'overall_assessment':
                review['overall_assessment'] += line + '\n'
            elif current_section == 'recommendation':
                if 'approve' in line.lower():
                    review['recommendation'] = 'approve'
                elif 'request changes' in line.lower():
                    review['recommendation'] = 'request_changes'

        return review

    def generate_documentation(
        self,
        files: Dict[str, str],
        doc_type: str = "readme",
    ) -> str:
        """Generate documentation for project.

        Args:
            files: Dictionary of file paths and their content
            doc_type: Type of documentation (readme, api, user_guide)

        Returns:
            Generated documentation
        """
        prompt = f"""Generate {doc_type} documentation for the following project:

Files:
"""

        for file_path, content in files.items():
            prompt += f"\n### {file_path}\n```\n{content[:500]}...\n```\n"

        prompt += f"""
Requirements:
- Clear and comprehensive documentation
- Include installation instructions
- Provide usage examples
- Document all public APIs (if applicable)
- Follow documentation best practices
"""

        response = self.client.generate(prompt)
        return response.content

    def chat(self, message: str, include_context: bool = True) -> str:
        """Chat with AI Agent.

        Args:
            message: User message
            include_context: Whether to include project context

        Returns:
            AI response
        """
        # Build conversation history
        messages = self.conversation_history.copy()

        # Add context if available
        if include_context and self.project_context:
            context_msg = f"""Project Context:
- Name: {self.project_context.project_name}
- Type: {self.project_context.project_type}
- Description: {self.project_context.description}
- Tech Stack: {', '.join(self.project_context.tech_stack)}
- Features: {', '.join(self.project_context.features)}

"""
            messages.append({"role": "system", "content": context_msg})

        # Add user message
        messages.append({"role": "user", "content": message})

        # Get response
        response = self.client.chat(messages)

        # Update conversation history
        messages.append({"role": "assistant", "content": response.content})
        self.conversation_history = messages

        return response.content

    def clear_conversation(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []

    def get_project_summary(self) -> Dict[str, Any]:
        """Get project summary.

        Returns:
            Dictionary with project information
        """
        return {
            "context": asdict(self.project_context) if self.project_context else None,
            "tasks": [asdict(task) for task in self.tasks],
            "conversation_length": len(self.conversation_history),
        }

    def export_project(self, output_dir: Path) -> None:
        """Export project files to directory.

        Args:
            output_dir: Output directory path
        """
        if not self.project_context:
            raise ValueError("No project initialized")

        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate and save all project files
        for task in self.tasks:
            if task.task_type == "create" and task.files:
                for file_path in task.files:
                    file_content = self.create_new_file(
                        file_path,
                        task.description,
                    )
                    full_path = output_dir / file_path
                    full_path.parent.mkdir(parents=True, exist_ok=True)
                    full_path.write_text(file_content)
