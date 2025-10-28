"""
Code validation utilities for safe code execution.
Validates Python code for security and safety before execution.
"""

import ast
from typing import List, Optional, Tuple
from dataclasses import dataclass

from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ValidationResult:
    """Result of code validation."""
    is_safe: bool
    error: Optional[str] = None
    warnings: List[str] = None
    
    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


class CodeValidator:
    """Validates Python code for security and safety."""
    
    def __init__(self):
        self.forbidden_imports = settings.forbidden_imports
        self.allowed_imports = settings.allowed_imports
        self.forbidden_functions = [
            'eval', 'exec', 'compile', '__import__',
            'open', 'input', 'globals', 'locals',
            'vars', 'dir', 'help', 'breakpoint'
        ]
    
    def validate(self, code: str) -> ValidationResult:
        """
        Validate code for security issues.
        
        Args:
            code: Python code to validate
        
        Returns:
            ValidationResult with safety status and any errors
        """
        # Check for empty code
        if not code or not code.strip():
            return ValidationResult(
                is_safe=False,
                error="Code is empty"
            )
        
        # Try to parse the code
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return ValidationResult(
                is_safe=False,
                error=f"Syntax Error: {str(e)}"
            )
        except Exception as e:
            return ValidationResult(
                is_safe=False,
                error=f"Parse Error: {str(e)}"
            )
        
        warnings = []
        
        # Walk through the AST and check for dangerous operations
        for node in ast.walk(tree):
            # Check imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in self.forbidden_imports:
                        return ValidationResult(
                            is_safe=False,
                            error=f"Forbidden import: '{alias.name}' is not allowed for security reasons"
                        )
                    if alias.name not in self.allowed_imports:
                        warnings.append(
                            f"Import '{alias.name}' is not in the standard allowed list. "
                            "It may not be available in the sandbox."
                        )
            
            # Check from imports
            if isinstance(node, ast.ImportFrom):
                if node.module in self.forbidden_imports:
                    return ValidationResult(
                        is_safe=False,
                        error=f"Forbidden import: 'from {node.module}' is not allowed"
                    )
            
            # Check function calls
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in self.forbidden_functions:
                        return ValidationResult(
                            is_safe=False,
                            error=f"Forbidden function: '{node.func.id}()' is not allowed"
                        )
            
            # Check for file operations
            if isinstance(node, ast.With):
                if any(isinstance(item.context_expr, ast.Call) and
                       isinstance(item.context_expr.func, ast.Name) and
                       item.context_expr.func.id == 'open'
                       for item in node.items):
                    return ValidationResult(
                        is_safe=False,
                        error="File operations are not allowed"
                    )
            
            # Check for infinite loops (basic check)
            if isinstance(node, ast.While):
                if isinstance(node.test, ast.Constant) and node.test.value is True:
                    warnings.append(
                        "Detected 'while True:' loop. Make sure it has a break condition "
                        "or it will timeout."
                    )
        
        logger.info(f"Code validation passed{' with warnings' if warnings else ''}")
        return ValidationResult(is_safe=True, warnings=warnings)
    
    def check_complexity(self, code: str) -> Tuple[int, str]:
        """
        Check code complexity (lines, nesting depth).
        
        Returns:
            Tuple of (complexity_score, feedback)
        """
        try:
            tree = ast.parse(code)
            lines = len(code.split('\n'))
            
            # Count nesting depth
            max_depth = self._get_max_depth(tree)
            
            if lines > 100:
                return 8, "Code is quite long. Consider breaking it into functions."
            elif max_depth > 5:
                return 7, "Code has deep nesting. Consider simplifying the logic."
            elif lines > 50:
                return 6, "Code is moderately long but manageable."
            else:
                return 5, "Code length and complexity are appropriate."
        
        except Exception as e:
            logger.warning(f"Could not analyze code complexity: {e}")
            return 5, ""
    
    def _get_max_depth(self, node, current_depth=0) -> int:
        """Recursively calculate maximum nesting depth."""
        max_depth = current_depth
        
        # Increase depth for control flow structures
        if isinstance(node, (ast.If, ast.For, ast.While, ast.With, ast.Try)):
            current_depth += 1
        
        for child in ast.iter_child_nodes(node):
            child_depth = self._get_max_depth(child, current_depth)
            max_depth = max(max_depth, child_depth)
        
        return max_depth


# Global validator instance
validator = CodeValidator()


def validate_code(code: str) -> ValidationResult:
    """
    Convenience function to validate code.
    
    Args:
        code: Python code to validate
    
    Returns:
        ValidationResult
    """
    return validator.validate(code)


__all__ = ['CodeValidator', 'ValidationResult', 'validate_code', 'validator']


