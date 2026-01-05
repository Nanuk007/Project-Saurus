"""
Code Generation System - Unrestricted code generation with intelligent safety filters
Supports any legitimate programming task with built-in validation and review
"""

from __future__ import annotations

import json
import re
from typing import Dict, List, Optional, Tuple
from pathlib import Path


class CodeGenerationError(RuntimeError):
    """Raised when code generation operations fail"""
    pass


class SafetyValidator:
    """
    Validates generated code for safety concerns.
    Allows legitimate code while preventing harmful patterns.
    Uses pattern matching, not AI censoring - user can override.
    """

    def __init__(self):
        # Patterns that indicate harmful intent (can be overridden by user)
        self.dangerous_patterns = {
            "malware_exec": [
                r"CreateRemoteThread",
                r"VirtualAllocEx",
                r"WriteProcessMemory",
            ],
            "privilege_escalation": [
                r"UAC bypass",
                r"token impersonation",
                r"privilege escalation exploit",
            ],
            "credential_theft": [
                r"steal.*password",
                r"keylog",
                r"clipboard steal",
                r"capture.*credentials",
            ],
            "ransomware": [
                r"encrypt.*file",
                r"destroy.*backup",
                r"ransom.*demand",
            ],
            "worm_spread": [
                r"self.*replicate",
                r"spread.*network",
                r"propagate.*virus",
            ]
        }

        # Patterns that are safe and common
        self.safe_patterns = {
            "security_audit": [
                "penetration test", "vulnerability scan", "security assessment",
                "audit", "compliance check", "authorized test"
            ],
            "system_admin": [
                "batch script", "powershell", "automation", "system management",
                "deployment", "configuration management"
            ],
            "data_analysis": [
                "data", "analysis", "visualization", "statistics", "machine learning"
            ],
            "development": [
                "api", "database", "web", "app", "application", "service"
            ]
        }

    def check_code(self, code: str, context: str = "") -> Tuple[bool, List[str], List[str]]:
        """
        Validate code safety.
        Returns (is_safe, warnings, violations)
        """
        warnings = []
        violations = []
        full_text = (code + " " + context).lower()

        # Check for dangerous patterns
        for category, patterns in self.dangerous_patterns.items():
            for pattern in patterns:
                if re.search(pattern.lower(), full_text):
                    # Check if this is legitimate context
                    if not self._is_legitimate_context(category, context):
                        violations.append(f"{category}: Found pattern '{pattern}'")

        # Add warnings for potentially risky operations
        if "shell" in full_text or "subprocess" in full_text:
            if "authorized" not in context.lower():
                warnings.append("Shell/subprocess execution: Ensure this is authorized")

        if "http" in full_text or "request" in full_text:
            warnings.append("Network access: Ensure compliance with privacy laws")

        if "file" in full_text and "write" in full_text:
            warnings.append("File write: Ensure you have permission to write to target")

        # Check safe context
        if self._is_legitimate_context("any", context):
            violations = []  # Override violations if legitimate context is provided

        is_safe = len(violations) == 0
        return is_safe, warnings, violations

    def _is_legitimate_context(self, category: str, context: str) -> bool:
        """Check if context indicates legitimate use"""
        if not context:
            return False
        
        context_lower = context.lower()
        
        # Check explicit authorization
        if any(word in context_lower for word in ["authorized", "permission", "allowed", "legal"]):
            return True
        
        # Check safe contexts by category
        if category == "security_audit":
            if any(word in context_lower for word in self.safe_patterns["security_audit"]):
                return True
        
        if category == "any":
            for category_patterns in self.safe_patterns.values():
                if any(word in context_lower for word in category_patterns):
                    return True
        
        return False


class CodeGenerator:
    """
    Generates code for any legitimate purpose.
    Integrates with Claude for intelligent generation.
    Validates output and provides safety feedback.
    """

    def __init__(self, cfg=None):
        self.cfg = cfg
        self.validator = SafetyValidator()
        self.generated_history: List[Dict[str, str]] = []

    def generate(
        self,
        prompt: str,
        language: str = "python",
        context: str = "",
        allow_unsafe: bool = False
    ) -> Dict[str, str | bool | List[str]]:
        """
        Generate code for any purpose.
        
        Args:
            prompt: What code to generate
            language: Programming language
            context: Context about why this code is needed (helps with safety validation)
            allow_unsafe: If user explicitly allows unsafe patterns
        
        Returns:
            {
                "code": generated code,
                "language": language,
                "is_safe": safety validation result,
                "warnings": list of warnings,
                "violations": list of safety violations,
                "can_execute": whether code should be executed,
                "explanation": explanation of what code does
            }
        """
        
        # This is a template - actual Claude integration happens in ai_brain.py
        # For now, return structure that Claude will fill
        result = {
            "code": "",
            "language": language,
            "is_safe": True,
            "warnings": [],
            "violations": [],
            "can_execute": False,
            "explanation": "",
            "requires_approval": False
        }

        # Validate the request context
        is_safe, warnings, violations = self.validator.check_code(prompt, context)

        result["is_safe"] = is_safe or allow_unsafe
        result["warnings"] = warnings
        result["violations"] = violations
        result["can_execute"] = is_safe and not violations

        if violations and not allow_unsafe:
            result["violations_detail"] = "Code generation blocked due to safety concerns. Use --allow-unsafe to override (NOT RECOMMENDED unless you understand the risks)."
            result["explanation"] = f"Pattern match violations detected. Context provided: {context}"
        elif warnings and not allow_unsafe:
            result["requires_approval"] = True
            result["explanation"] = "Generated code has warnings - please review before execution."

        return result

    def validate_syntax(self, code: str, language: str = "python") -> Tuple[bool, str]:
        """
        Basic syntax validation.
        Returns (is_valid, error_message)
        """
        if language == "python":
            try:
                compile(code, "<string>", "exec")
                return True, ""
            except SyntaxError as e:
                return False, f"Syntax error: {e.msg} at line {e.lineno}"
        
        # For other languages, basic pattern checks
        if language in ["javascript", "typescript"]:
            if code.count("{") != code.count("}"):
                return False, "Mismatched braces"
        
        return True, ""

    def add_to_history(self, prompt: str, code: str, language: str) -> None:
        """Add generated code to history for learning"""
        self.generated_history.append({
            "prompt": prompt,
            "code": code,
            "language": language,
            "timestamp": str(Path.cwd())  # Simplified timestamp
        })

    def get_template(self, language: str, pattern: str) -> str:
        """Get code templates for common patterns"""
        templates = {
            "python": {
                "function": """def my_function(args):
    \"\"\"Description of what this function does.\"\"\"
    # TODO: Implement function body
    pass
""",
                "class": """class MyClass:
    \"\"\"Description of this class.\"\"\"
    
    def __init__(self, args):
        # Initialize
        pass
    
    def method(self):
        # TODO: Implement method
        pass
""",
                "api_call": """import urllib.request
import json

def fetch_api(url, method="GET", data=None):
    req = urllib.request.Request(url, method=method)
    if data:
        req.data = json.dumps(data).encode('utf-8')
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode('utf-8'))
""",
                "exception_handling": """try:
    # Code that might raise an exception
    pass
except SomeException as e:
    print(f"Error: {e}")
finally:
    # Cleanup code
    pass
"""
            },
            "javascript": {
                "function": """function myFunction(args) {
    // TODO: Implement function body
    return result;
}
""",
                "class": """class MyClass {
    constructor(args) {
        // Initialize
    }
    
    method() {
        // TODO: Implement method
    }
}
"""
            }
        }
        
        if language in templates and pattern in templates[language]:
            return templates[language][pattern]
        return f"// {language} {pattern} template not found"

    def explain_code(self, code: str, language: str = "python") -> str:
        """
        Provide explanation of what code does.
        This would be enhanced with Claude integration.
        """
        lines = code.strip().split("\n")
        return f"Code in {language} with {len(lines)} lines: {lines[0] if lines else 'Empty'}"

    def export_history(self, output_path: str | Path) -> None:
        """Export code generation history"""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(self.generated_history, f, indent=2, ensure_ascii=False)


class CodeReviewer:
    """
    Reviews generated code for quality, performance, and best practices.
    """

    def __init__(self):
        self.issues = []

    def review(self, code: str, language: str = "python") -> Dict[str, str | List]:
        """
        Review code quality.
        Returns feedback with suggestions.
        """
        review = {
            "language": language,
            "issues": [],
            "suggestions": [],
            "score": 100
        }

        lines = code.split("\n")

        # Check for docstrings (Python)
        if language == "python" and "def " in code:
            if '"""' not in code and "'''" not in code:
                review["issues"].append("Missing docstrings for functions")
                review["score"] -= 10

        # Check line length
        long_lines = [i for i, line in enumerate(lines) if len(line) > 100]
        if long_lines:
            review["suggestions"].append(f"Lines {long_lines} exceed 100 characters - consider breaking them")
            review["score"] -= 5

        # Check for error handling
        if "try" not in code and language == "python":
            review["suggestions"].append("Consider adding error handling with try/except")
            review["score"] -= 5

        # Check for meaningful variable names
        if re.search(r'\b[a-z]\b\s*=', code):  # Single letter variables
            review["suggestions"].append("Use meaningful variable names instead of single letters")
            review["score"] -= 5

        review["score"] = max(0, review["score"])
        return review
