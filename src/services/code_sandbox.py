"""
Code execution sandbox for safely running learner code.
Uses subprocess isolation with resource limits and timeout controls.
"""

import subprocess
import tempfile
import os
import time
import resource
import platform
from pathlib import Path
from typing import Optional

from src.models.data_models import ExecutionResult
from src.utils.validators import validate_code, ValidationResult
from src.utils.logger import get_logger
from src.config import settings

logger = get_logger(__name__)


class CodeSandbox:
    """
    Secure code execution sandbox.
    Executes Python code in isolated subprocess with resource limits.
    """
    
    def __init__(
        self,
        timeout: int = None,
        memory_limit_mb: int = None
    ):
        """
        Initialize code sandbox.
        
        Args:
            timeout: Execution timeout in seconds (default from settings)
            memory_limit_mb: Memory limit in MB (default from settings)
        """
        self.timeout = timeout or settings.code_timeout_seconds
        self.memory_limit_mb = memory_limit_mb or settings.code_memory_limit_mb
        self.is_unix = platform.system() in ['Linux', 'Darwin']
    
    def execute(self, code: str, input_data: Optional[str] = None) -> ExecutionResult:
        """
        Execute Python code in sandbox.
        
        Args:
            code: Python code to execute
            input_data: Optional stdin input for the code
        
        Returns:
            ExecutionResult with output, errors, and execution stats
        """
        # Validate code first
        validation = validate_code(code)
        if not validation.is_safe:
            logger.warning(f"Code validation failed: {validation.error}")
            return ExecutionResult(
                success=False,
                output="",
                errors=f"❌ Validation Error: {validation.error}",
                execution_time=0.0,
                memory_used=0,
                exit_code=-1
            )
        
        # Log warnings if any
        if validation.warnings:
            logger.info(f"Code validation warnings: {validation.warnings}")
        
        # Create temporary file for code
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.py',
            delete=False,
            encoding='utf-8'
        ) as temp_file:
            temp_file.write(code)
            temp_file_path = temp_file.name
        
        try:
            start_time = time.time()
            
            # Execute code in subprocess
            if self.is_unix:
                result = self._execute_unix(temp_file_path, input_data)
            else:
                result = self._execute_windows(temp_file_path, input_data)
            
            execution_time = time.time() - start_time
            
            # Update execution time
            result.execution_time = execution_time
            
            logger.info(
                f"Code execution completed: "
                f"success={result.success}, time={execution_time:.2f}s"
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Unexpected error during code execution: {e}", exc_info=True)
            return ExecutionResult(
                success=False,
                output="",
                errors=f"❌ Execution Error: {str(e)}",
                execution_time=0.0,
                memory_used=0,
                exit_code=-1
            )
        
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.warning(f"Could not delete temp file: {e}")
    
    def _execute_unix(self, file_path: str, input_data: Optional[str]) -> ExecutionResult:
        """Execute code on Unix-like systems (Linux, macOS) with resource limits."""
        
        def set_limits():
            """Set resource limits for the subprocess."""
            # CPU time limit
            resource.setrlimit(
                resource.RLIMIT_CPU,
                (self.timeout, self.timeout)
            )
            
            # Memory limit (address space)
            memory_bytes = self.memory_limit_mb * 1024 * 1024
            try:
                resource.setrlimit(
                    resource.RLIMIT_AS,
                    (memory_bytes, memory_bytes)
                )
            except ValueError:
                # On macOS, this might fail - just log warning
                logger.warning("Could not set memory limit on this system")
        
        try:
            result = subprocess.run(
                ['python3', file_path],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                input=input_data,
                preexec_fn=set_limits
            )
            
            return ExecutionResult(
                success=result.returncode == 0,
                output=result.stdout,
                errors=result.stderr,
                execution_time=0.0,  # Will be set by caller
                memory_used=0,  # Difficult to measure accurately
                exit_code=result.returncode
            )
        
        except subprocess.TimeoutExpired:
            logger.warning(f"Code execution timed out after {self.timeout}s")
            return ExecutionResult(
                success=False,
                output="",
                errors=f"⏱️ Execution timed out after {self.timeout} seconds. "
                       "Your code might have an infinite loop or is taking too long.",
                execution_time=float(self.timeout),
                memory_used=0,
                exit_code=-1
            )
        
        except Exception as e:
            logger.error(f"Unix execution error: {e}")
            return ExecutionResult(
                success=False,
                output="",
                errors=f"❌ Execution error: {str(e)}",
                execution_time=0.0,
                memory_used=0,
                exit_code=-1
            )
    
    def _execute_windows(self, file_path: str, input_data: Optional[str]) -> ExecutionResult:
        """Execute code on Windows (limited resource control)."""
        try:
            result = subprocess.run(
                ['python', file_path],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                input=input_data
            )
            
            return ExecutionResult(
                success=result.returncode == 0,
                output=result.stdout,
                errors=result.stderr,
                execution_time=0.0,
                memory_used=0,
                exit_code=result.returncode
            )
        
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output="",
                errors=f"⏱️ Execution timed out after {self.timeout} seconds.",
                execution_time=float(self.timeout),
                memory_used=0,
                exit_code=-1
            )
        
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                errors=f"❌ Execution error: {str(e)}",
                execution_time=0.0,
                memory_used=0,
                exit_code=-1
            )
    
    def test_code(self, code: str, test_cases: list) -> dict:
        """
        Test code against multiple test cases.
        
        Args:
            code: Python code to test
            test_cases: List of dicts with 'input' and 'expected_output'
        
        Returns:
            Dict with test results
        """
        results = []
        passed = 0
        
        for i, test_case in enumerate(test_cases, 1):
            test_input = test_case.get('input', '')
            expected = test_case.get('expected_output', '').strip()
            
            result = self.execute(code, input_data=test_input)
            actual = result.output.strip()
            
            is_pass = actual == expected and result.success
            if is_pass:
                passed += 1
            
            results.append({
                'test_number': i,
                'input': test_input,
                'expected': expected,
                'actual': actual,
                'passed': is_pass,
                'errors': result.errors if not result.success else None
            })
        
        return {
            'total_tests': len(test_cases),
            'passed': passed,
            'failed': len(test_cases) - passed,
            'success_rate': (passed / len(test_cases) * 100) if test_cases else 0,
            'results': results
        }


# Global sandbox instance
sandbox = CodeSandbox()


def execute_code(code: str, input_data: Optional[str] = None) -> ExecutionResult:
    """
    Convenience function to execute code using global sandbox.
    
    Args:
        code: Python code to execute
        input_data: Optional stdin input
    
    Returns:
        ExecutionResult
    """
    return sandbox.execute(code, input_data)


__all__ = ['CodeSandbox', 'sandbox', 'execute_code']


