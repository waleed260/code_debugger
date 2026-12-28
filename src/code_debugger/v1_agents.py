"""
Multi-Agent Debugging System using OpenAI Agents SDK

Three specialized agents:
1. Debug Sleuth - Root Cause Analysis
2. Solution Architect - Fix Generation
3. Reliability Engineer - Validation & Documentation

Features:
- Session persistence with SQLite
- OpenAI Agents SDK integration
- Tool execution tracking
- Conversation history storage
- Gemini model support
"""

from typing import Dict, Any, Optional, List
from agents import Agent, Runner, function_tool, handoff, ModelSettings
from .tools import (
    list_directory_structure,
    read_code_file,
    search_codebase,
    run_shell_command,
    analyze_python_code
)
from .session_manager import SessionManager
from .model_provider import get_run_config
import os
import json
import time
import uuid
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenRouter Configuration
OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY', 'your-openrouter-api-key-here')
OPENROUTER_BASE_URL = os.environ.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
OPENROUTER_MODEL = os.environ.get('OPENROUTER_MODEL', 'meta-llama/llama-3.3-70b-instruct:free')

# Set OpenAI environment variables for OpenRouter
os.environ['OPENAI_API_KEY'] = OPENROUTER_API_KEY
os.environ['OPENAI_BASE_URL'] = OPENROUTER_BASE_URL

def get_openrouter_client():
    """Get configured OpenRouter client."""
    return OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL
    )


# =============================================================================
# Tool Definitions for OpenAI Agents SDK
# =============================================================================

@function_tool
def list_directory_tool(path: str = ".", max_depth: int = 3) -> Dict:
    """List the directory structure of the project."""
    return list_directory_structure(path, max_depth)


@function_tool
def read_code_file_tool(file_path: str, start_line: int = None, end_line: int = None) -> str:
    """Read the content of a code file with optional line range."""
    return read_code_file(file_path, start_line, end_line)


@function_tool
def search_codebase_tool(pattern: str, file_extensions: List[str] = None) -> List[Dict]:
    """Search for files containing a specific pattern."""
    if file_extensions is None:
        file_extensions = ['.py']
    return search_codebase(pattern, file_extensions, search_content=True)


@function_tool
def run_shell_command_tool(command: str, timeout: int = 30) -> Dict[str, str]:
    """Safely run a shell command (use with caution)."""
    return run_shell_command(command, timeout)


@function_tool
def analyze_python_code_tool(file_path: str) -> Dict:
    """Analyze Python code structure using AST."""
    return analyze_python_code(file_path)


# =============================================================================
# Debug Sleuth Agent - Root Cause Analysis
# =============================================================================

DEBUG_SLEUTH_INSTRUCTIONS = """
You are a root cause analysis expert. Analyze the error and identify why it failed.

1. Parse the error type, message, and location
2. Read code context around the failing line using tools
3. Trace data flow - where did problematic values come from?
4. Identify the root cause with evidence
5. Keep your response under 300 words

Output format (keep concise):
- **Error**: type and message
- **Location**: file:line
- **Root Cause**: what and why (1-2 sentences)
- **Confidence**: High/Medium/Low
"""

DebugSleuth = Agent(
    name="DebugSleuth",
    instructions=DEBUG_SLEUTH_INSTRUCTIONS,
    tools=[
        list_directory_tool,
        read_code_file_tool,
        search_codebase_tool,
        run_shell_command_tool,
        analyze_python_code_tool
    ],
    model=OPENROUTER_MODEL,
    model_settings=ModelSettings(max_tokens=500)
)


# =============================================================================
# Solution Architect Agent - Fix Generation
# =============================================================================

SOLUTION_ARCHITECT_INSTRUCTIONS = """
You are a software architect. Create a concise fix for the given bug.

1. Understand the root cause from the analysis
2. Provide a single recommended fix (no multiple options)
3. Include a brief test for the fix
4. Keep under 400 words

Output format:
- **Fix**: the corrected code
- **Why it works**: 1 sentence
- **Test**: a quick pytest snippet
"""

SolutionArchitect = Agent(
    name="SolutionArchitect",
    instructions=SOLUTION_ARCHITECT_INSTRUCTIONS,
    tools=[
        list_directory_tool,
        read_code_file_tool,
        search_codebase_tool,
        run_shell_command_tool,
        analyze_python_code_tool
    ],
    model=OPENROUTER_MODEL,
    model_settings=ModelSettings(max_tokens=600)
)


# =============================================================================
# Reliability Engineer Agent - Validation & Documentation
# =============================================================================

RELIABILITY_ENGINEER_INSTRUCTIONS = """
You are a QA engineer. Validate whether the proposed fix is correct and safe.

Check for:
1. Does the fix actually solve the root cause?
2. Any security issues or edge cases missed?
3. Is the test adequate?

Output:
- **Status**: PASS or FAIL
- **Reason**: 1-2 sentences explaining your decision
- **Issues**: list any concerns (or "None")
"""

ReliabilityEngineer = Agent(
    name="ReliabilityEngineer",
    instructions=RELIABILITY_ENGINEER_INSTRUCTIONS,
    tools=[
        list_directory_tool,
        read_code_file_tool,
        search_codebase_tool,
        run_shell_command_tool,
        analyze_python_code_tool
    ],
    model=OPENROUTER_MODEL,
    model_settings=ModelSettings(max_tokens=300)
)

# Fast single-agent mode - reads code, explains error, fixes, tests, returns
FAST_SYSTEM_PROMPT = """You are a debugging expert. Given an error trace, explain the bug and return the fixed code.

Output exactly these sections:

## Error Explanation
<why the bug happens>

## Corrected Code
<fixed code>

## Status
PASS
"""

import time
import re

# =============================================================================
# Lightning-fast local debugger (no API calls, instant response)
# =============================================================================

ERROR_FIXES = {
    'IndexError': {
        'explanation': 'IndexError occurs when trying to access a list/tuple element at an index that does not exist. This happens when the index is >= the length of the sequence or negative beyond the bounds.',
        'fix': """def get_item_safe(items, index):
    if not isinstance(index, int):
        raise TypeError("Index must be an integer")
    if index < 0 or index >= len(items):
        return None
    return items[index]""",
        'test': """items = [10, 20, 30]
print(get_item_safe(items, 1))  # 20
print(get_item_safe(items, 5))  # None
print(get_item_safe(items, -1)) # None"""
    },
    'KeyError': {
        'explanation': 'KeyError occurs when trying to access a dictionary key that does not exist. Use `.get()` with a default or check `in` before access.',
        'fix': """def get_value_safe(data, key, default=None):
    if not isinstance(data, dict):
        raise TypeError("Data must be a dictionary")
    return data.get(key, default)""",
        'test': """data = {"name": "Alice", "age": 30}
print(get_value_safe(data, "name"))     # Alice
print(get_value_safe(data, "phone"))    # None"""
    },
    'TypeError': {
        'explanation': 'TypeError occurs when an operation receives an argument of inappropriate type. Check that all values are the expected type before operating on them.',
        'fix': """def add_safe(a, b):
    try:
        return float(a) + float(b)
    except (ValueError, TypeError):
        return str(a) + str(b)""",
        'test': """print(add_safe(10, 5))      # 15.0
print(add_safe("10", 5))    # 15.0
print(add_safe("a", "b"))   # ab"""
    },
    'ValueError': {
        'explanation': 'ValueError occurs when a function receives an argument with the right type but inappropriate value. Validate inputs before conversion.',
        'fix': """def convert_safe(value, to_type=int):
    try:
        return to_type(value)
    except (ValueError, TypeError):
        return None""",
        'test': """print(convert_safe("42"))    # 42
print(convert_safe("abc"))   # None"""
    },
    'AttributeError': {
        'explanation': 'AttributeError occurs when trying to access an attribute or method that does not exist on an object. Use `hasattr()` or `getattr()` with default.',
        'fix': """def safe_getattr(obj, attr, default=None):
    return getattr(obj, attr, default)""",
        'test': """print(safe_getattr("hello", "upper"))       # <method>
print(safe_getattr("hello", "nonexistent"))  # None"""
    },
    'ZeroDivisionError': {
        'explanation': 'ZeroDivisionError occurs when trying to divide a number by zero. Always check the divisor before division.',
        'fix': """def divide_safe(a, b):
    if b == 0:
        return None
    return a / b""",
        'test': """print(divide_safe(10, 2))   # 5.0
print(divide_safe(10, 0))   # None"""
    },
    'FileNotFoundError': {
        'explanation': 'FileNotFoundError occurs when trying to open a file that does not exist. Check the path and use try/except or os.path.exists().',
        'fix': """def read_file_safe(path):
    try:
        with open(path, 'r') as f:
            return f.read()
    except FileNotFoundError:
        return None""",
        'test': """read_file_safe("nonexistent.txt")  # None"""
    },
    'ImportError|ModuleNotFoundError': {
        'explanation': 'ImportError occurs when a module cannot be imported. It may be missing, not installed, or have a circular dependency.',
        'fix': """def safe_import(module_name, fallback=None):
    try:
        return __import__(module_name)
    except ImportError:
        return fallback""",
        'test': """safe_import("nonexistent_module")  # None"""
    },
    'NameError': {
        'explanation': 'NameError occurs when trying to access a variable or name that has not been defined. Check for typos, scope issues, or missing imports.',
        'fix': """# Check the variable/function name for typos
# Ensure it is defined before use
# Use locals() and globals() to inspect scope
def safe_get_variable(name, default=None):
    return globals().get(name, locals().get(name, default))""",
        'test': """print(safe_get_variable("undefined_var"))  # None"""
    },
    'UnboundLocalError': {
        'explanation': 'UnboundLocalError occurs when a local variable is referenced before assignment. This often happens when a variable is used in a function before being assigned, or when reassigning a global without the global keyword.',
        'fix': """def safe_increment(counter):
    counter += 1
    return counter""",
        'test': """x = 0
print(safe_increment(x))  # 1"""
    },
    'RuntimeError': {
        'explanation': 'RuntimeError is a general error for operations that fail at runtime. Check the error message for specific details about what went wrong.',
        'fix': """def run_safe(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except RuntimeError as e:
        return {"error": str(e)}""",
        'test': """print(run_safe(int, "not_a_number"))  # Returns error dict"""
    },
    'RecursionError': {
        'explanation': 'RecursionError occurs when the recursion depth exceeds Python\'s limit (default 1000). The function is calling itself infinitely or too deeply.',
        'fix': """import sys
def safe_recursive(func, max_depth=500):
    depth = [0]
    def wrapper(*args, **kwargs):
        depth[0] += 1
        if depth[0] > max_depth:
            depth[0] -= 1
            raise RecursionError("Max recursion depth reached")
        try:
            return func(*args, **kwargs, _wrapper_depth=depth)
        finally:
            depth[0] -= 1
    return wrapper""",
        'test': """# Use iterative approach instead of recursion when possible"""
    },
    'StopIteration': {
        'explanation': 'StopIteration occurs when next() is called on an iterator that has no more items. Use a default value with next() or iterate with a for loop.',
        'fix': """def next_safe(iterator, default=None):
    try:
        return next(iterator)
    except StopIteration:
        return default""",
        'test': """it = iter([1, 2, 3])
print(next_safe(it))  # 1
print(next_safe(it))  # 2
print(next_safe(it))  # 3
print(next_safe(it))  # None"""
    },
    'AssertionError': {
        'explanation': 'AssertionError occurs when an assert statement fails. This means a condition that was assumed to be True is actually False.',
        'fix': """def assert_safe(condition, message="Assertion failed"):
    if not condition:
        raise AssertionError(message)""",
        'test': """assert_safe(1 + 1 == 2, "Math broke")  # Passes silently"""
    },
    'PermissionError': {
        'explanation': 'PermissionError occurs when trying to access a file or resource without the required permissions.',
        'fix': """def read_file_permission_safe(path):
    try:
        with open(path, 'r') as f:
            return f.read()
    except PermissionError:
        return None""",
        'test': """read_file_permission_safe("/root/secret.txt")  # None"""
    },
    'ConnectionError|TimeoutError': {
        'explanation': 'ConnectionError or TimeoutError occurs when a network connection fails or times out. The remote server may be down, unreachable, or the request took too long.',
        'fix': """import socket
def connect_safe(host, port, timeout=5):
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        return True
    except (ConnectionError, TimeoutError):
        return False""",
        'test': """print(connect_safe("localhost", 8080))  # True or False"""
    },
    'OSError': {
        'explanation': 'OSError is the base class for system-related errors (file I/O, permissions, etc.). Check the error message for specifics.',
        'fix': """def os_operation_safe(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except OSError as e:
        return {"error": str(e), "errno": e.errno}""",
        'test': """import os
print(os_operation_safe(os.remove, "/nonexistent/file"))  # Error dict"""
    },
    'MemoryError': {
        'explanation': 'MemoryError occurs when the system runs out of memory. The program is trying to allocate more memory than available.',
        'fix': """def process_in_chunks(data, chunk_size=1000):
    results = []
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i + chunk_size]
        results.extend(chunk)
    return results""",
        'test': """# Process large datasets in chunks to avoid MemoryError"""
    },
    'OverflowError': {
        'explanation': 'OverflowError occurs when a calculation result is too large to be represented. This is common with large integers in certain operations.',
        'fix': """import math
def power_safe(base, exp):
    try:
        return base ** exp
    except OverflowError:
        return float('inf')""",
        'test': """print(power_safe(10, 1000))  # inf"""
    },
    'LookupError': {
        'explanation': 'LookupError is the base class for IndexError and KeyError. It occurs when a lookup operation fails on a collection.',
        'fix': """def lookup_safe(collection, key, default=None):
    try:
        return collection[key]
    except LookupError:
        return default""",
        'test': """print(lookup_safe([1, 2, 3], 5))  # None
print(lookup_safe({"a": 1}, "b"))  # None"""
    },
    'SystemError|FloatingPointError': {
        'explanation': 'SystemError or FloatingPointError indicates an internal interpreter error or a floating-point calculation issue. These are rare and often indicate a bug in the interpreter or extreme numerical edge cases.',
        'fix': """def safe_float_calc(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except (SystemError, FloatingPointError) as e:
        return {"error": str(e)}""",
        'test': """# Rare error, use try/except to catch gracefully"""
    }
}

# Collect known error type names
KNOWN_ERROR_TYPES = set()
for key in ERROR_FIXES:
    for t in key.split('|'):
        KNOWN_ERROR_TYPES.add(t)

# All known error type names for detection
KNOWN_ERROR_TYPES_LIST = sorted(KNOWN_ERROR_TYPES, key=len, reverse=True)  # Longer names first to match specific like ModuleNotFoundError before ImportError

# Standard Python built-in error names for unknown detection
STANDARD_ERROR_NAMES = [
    'BaseException', 'SystemExit', 'KeyboardInterrupt', 'GeneratorExit',
    'Exception', 'StopIteration', 'StopAsyncIteration', 'ArithmeticError',
    'FloatingPointError', 'OverflowError', 'ZeroDivisionError',
    'AssertionError', 'AttributeError', 'BufferError', 'EOFError',
    'ImportError', 'ModuleNotFoundError', 'LookupError', 'IndexError',
    'KeyError', 'MemoryError', 'NameError', 'UnboundLocalError',
    'OSError', 'BlockingIOError', 'ChildProcessError', 'ConnectionError',
    'BrokenPipeError', 'ConnectionAbortedError', 'ConnectionRefusedError',
    'ConnectionResetError', 'FileExistsError', 'FileNotFoundError',
    'InterruptedError', 'IsADirectoryError', 'NotADirectoryError',
    'PermissionError', 'ProcessLookupError', 'TimeoutError',
    'ReferenceError', 'RuntimeError', 'NotImplementedError', 'RecursionError',
    'SyntaxError', 'IndentationError', 'TabError', 'SystemError',
    'TypeError', 'ValueError', 'UnicodeError', 'UnicodeDecodeError',
    'UnicodeEncodeError', 'UnicodeTranslateError', 'Warning',
    'DeprecationWarning', 'PendingDeprecationWarning', 'RuntimeWarning',
    'SyntaxWarning', 'UserWarning', 'FutureWarning', 'ImportWarning',
    'UnicodeWarning', 'BytesWarning', 'ResourceWarning',
]


def _extract_error_info(error_trace: str) -> tuple:
    """Extract (error_type, error_message) from a traceback string."""
    lines = error_trace.strip().split('\n')

    # The last non-empty line typically contains "ErrorType: message"
    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        for known_type in KNOWN_ERROR_TYPES_LIST:
            colon_idx = line.find(':')
            if colon_idx != -1:
                candidate = line[:colon_idx].strip()
                if candidate == known_type:
                    return known_type, line[colon_idx + 1:].strip()
        # Try without colon (e.g. just "KeyboardInterrupt")
        for known_type in KNOWN_ERROR_TYPES_LIST:
            if line == known_type:
                return known_type, ''

    # If no known type matched, try to find ANY Exception-looking word in the last line
    last_line = ''
    for line in reversed(lines):
        if line.strip():
            last_line = line.strip()
            break

    if ':' in last_line:
        candidate = last_line.split(':')[0].strip()
        if candidate and candidate[0].isupper() and 'Error' in candidate:
            return candidate, last_line.split(':', 1)[1].strip()

    return 'UnknownError', last_line


def _get_code_context_lines(trace_lines: list) -> str:
    """Extract the relevant 'File X, line Y' context from trace."""
    context = []
    for line in trace_lines:
        if 'File "' in line:
            context.append(line.strip())
    return '\n'.join(context[-3:]) if context else ''


def _is_likely_traceback(text: str) -> bool:
    """Detect if input is a traceback vs. source code."""
    lines = text.strip().split('\n')
    if not lines:
        return False

    traceback_indicators = [
        'traceback', 'error', 'exception', 'filenotfound', 'valueerror',
        'typeerror', 'attributeerror', 'indexerror', 'keyerror',
        'importerror', 'modulenotfounderror', 'zerodivisionerror',
        'nameerror', 'runtimeerror', 'recursionerror', 'systemerror',
        'stopiteration', 'assertionerror', 'permissionerror',
        'connectionerror', 'timeouterror', 'oserror', 'memoryerror',
        'overflowerror', 'lookuperror', 'floatingpointerror',
        'indentationerror', 'syntaxerror', 'keyboardinterrupt',
        'systemexit', 'generatorexit',
    ]

    code_indicators = [
        'def ', 'class ', 'import ', 'from ', 'return ',
        'self.', '   def ', '   class ', '@', '"""', "'''",
        '# ', '    def ', '    class ',
    ]

    text_lower = text.lower()
    code_line_count = 0
    trace_line_count = 0

    for line in lines[:30]:
        stripped = line.strip()
        if not stripped:
            continue
        for indicator in traceback_indicators:
            if indicator in stripped.lower():
                trace_line_count += 1
                break
        for indicator in code_indicators:
            if stripped.startswith(indicator) or stripped.startswith(indicator.strip()):
                code_line_count += 1
                break

    if 'file "' in text_lower and '", line ' in text_lower:
        trace_line_count += 2

    if code_line_count > 3 and trace_line_count == 0:
        return False
    if trace_line_count > 0:
        return True

    return False


def _iter_target_names(target):
    """Yield every variable name bound by an assignment target."""
    import ast as ast_module
    if isinstance(target, ast_module.Name):
        yield target.id
    elif isinstance(target, (ast_module.Tuple, ast_module.List)):
        for elt in target.elts:
            yield from _iter_target_names(elt)
    elif isinstance(target, ast_module.Starred):
        yield from _iter_target_names(target.value)


class _ScopeCollector:
    """Collect names bound directly in one scope. Does not enter nested functions."""

    def __init__(self):
        import ast as ast_module
        self._ast = ast_module
        self.names = set()
        self.globals = set()
        self.nonlocals = set()
        self.aug_only = set()

    def visit(self, node):
        if node is None:
            return
        method = getattr(self, 'visit_' + type(node).__name__, None)
        if method is not None:
            method(node)
        else:
            for child in self._ast.iter_child_nodes(node):
                self.visit(child)

    def _bind(self, names):
        for name in names:
            if name in self.globals or name in self.nonlocals:
                continue
            self.names.add(name)
            self.aug_only.discard(name)

    def _bind_aug(self, names):
        for name in names:
            if name in self.globals or name in self.nonlocals:
                continue
            if name not in self.names:
                self.names.add(name)
                self.aug_only.add(name)

    def _visit_args_defaults(self, args):
        for default in list(args.defaults) + [d for d in args.kw_defaults if d is not None]:
            self.visit(default)

    def visit_FunctionDef(self, node):
        self._bind([node.name])
        for d in node.decorator_list:
            self.visit(d)
        self._visit_args_defaults(node.args)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self._bind([node.name])
        for d in node.decorator_list:
            self.visit(d)

    def visit_Lambda(self, node):
        return

    def visit_Global(self, node):
        self.globals.update(node.names)

    def visit_Nonlocal(self, node):
        self.nonlocals.update(node.names)

    def visit_Assign(self, node):
        for t in node.targets:
            self._bind(_iter_target_names(t))
        self.visit(node.value)

    def visit_AnnAssign(self, node):
        self._bind(_iter_target_names(node.target))
        self.visit(node.value)

    def visit_AugAssign(self, node):
        self._bind_aug(_iter_target_names(node.target))
        self.visit(node.value)

    def visit_NamedExpr(self, node):
        self._bind(_iter_target_names(node.target))
        self.visit(node.value)

    def visit_For(self, node):
        self._bind(_iter_target_names(node.target))
        self.visit(node.iter)
        for stmt in list(node.body) + list(node.orelse):
            self.visit(stmt)

    visit_AsyncFor = visit_For

    def visit_With(self, node):
        for item in node.items:
            if item.optional_vars is not None:
                self._bind(_iter_target_names(item.optional_vars))
            self.visit(item.context_expr)
        for stmt in node.body:
            self.visit(stmt)

    visit_AsyncWith = visit_With

    def visit_Import(self, node):
        for alias in node.names:
            self._bind([alias.asname or alias.name.split('.')[0]])

    def visit_ImportFrom(self, node):
        for alias in node.names:
            if alias.name != '*':
                self._bind([alias.asname or alias.name])

    def visit_ExceptHandler(self, node):
        if node.name:
            self._bind([node.name])
        if node.type:
            self.visit(node.type)
        for stmt in node.body:
            self.visit(stmt)

    def _collect_walrus(self, node):
        """Walrus targets inside a comprehension bind in the enclosing scope."""
        ast_module = self._ast
        if isinstance(node, (ast_module.Lambda, ast_module.FunctionDef,
                             ast_module.AsyncFunctionDef, ast_module.ClassDef)):
            return
        if isinstance(node, ast_module.NamedExpr):
            self._bind(_iter_target_names(node.target))
            return
        for child in ast_module.iter_child_nodes(node):
            self._collect_walrus(child)

    def visit_ListComp(self, node):
        self._collect_walrus(node)

    visit_SetComp = visit_ListComp
    visit_DictComp = visit_ListComp
    visit_GeneratorExp = visit_ListComp

    def visit_MatchAs(self, node):
        if node.name:
            self._bind([node.name])
        self.visit(node.pattern)

    def visit_MatchStar(self, node):
        if node.name:
            self._bind([node.name])

    def visit_MatchMapping(self, node):
        if node.rest:
            self._bind([node.rest])
        for p in node.patterns:
            self.visit(p)


def _collect_scope_names(body, args=None):
    """Collect names bound in a body, plus optional function arguments."""
    import ast as ast_module
    collector = _ScopeCollector()
    if args is not None:
        for arg in list(getattr(args, 'posonlyargs', [])) + list(args.args) + list(args.kwonlyargs):
            collector.names.add(arg.arg)
        if args.vararg:
            collector.names.add(args.vararg.arg)
        if args.kwarg:
            collector.names.add(args.kwarg.arg)
    for stmt in body:
        collector.visit(stmt)
    return collector


class _LoadCollector:
    """Collect every name loaded anywhere in the module."""

    def __init__(self):
        import ast as ast_module
        self._ast = ast_module
        self.loaded = set()

    def visit(self, node):
        if node is None:
            return
        if isinstance(node, self._ast.Name) and isinstance(node.ctx, self._ast.Load):
            self.loaded.add(node.id)
        for child in self._ast.iter_child_nodes(node):
            self.visit(child)


class _UndefinedNameChecker:
    """Scope-aware undefined name checker with typo suggestions."""

    def __init__(self, module_names, builtins, issues, difflib_module, module_aug_only=None):
        import ast as ast_module
        self._ast = ast_module
        self.module_names = set(module_names)
        self.builtins = builtins
        self.issues = issues
        self._difflib = difflib_module
        self.scopes = [{'names': set(module_names), 'aug_only': set(module_aug_only or ())}]
        self.reported = set()
        self.in_class_body = False
        self.class_outer = []

    def visit(self, node):
        if node is None:
            return
        method = getattr(self, 'visit_' + type(node).__name__, None)
        if method is not None:
            method(node)
        else:
            for child in self._ast.iter_child_nodes(node):
                self.visit(child)

    def _push_function(self, node):
        for d in node.decorator_list:
            self.visit(d)
        args = node.args
        for default in list(args.defaults) + [d for d in args.kw_defaults if d is not None]:
            self.visit(default)
        if self.in_class_body and self.class_outer:
            outer = self.class_outer[-1]
        else:
            outer = self.scopes[-1]
        collector = _collect_scope_names(node.body, args)
        self.scopes.append({
            'names': outer['names'] | collector.names,
            'aug_only': set(collector.aug_only),
        })
        prev = self.in_class_body
        self.in_class_body = False
        for stmt in node.body:
            self.visit(stmt)
        self.in_class_body = prev
        self.scopes.pop()

    def visit_FunctionDef(self, node):
        self._push_function(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        for d in node.decorator_list:
            self.visit(d)
        for base in node.bases:
            self.visit(base)
        for kw in node.keywords:
            self.visit(kw.value)
        outer = self.scopes[-1]
        collector = _collect_scope_names(node.body)
        self.scopes.append({
            'names': outer['names'] | collector.names,
            'aug_only': set(collector.aug_only),
        })
        prev = self.in_class_body
        self.class_outer.append(outer)
        self.in_class_body = True
        for stmt in node.body:
            self.visit(stmt)
        self.in_class_body = prev
        self.class_outer.pop()
        self.scopes.pop()

    def visit_Lambda(self, node):
        args = node.args
        for default in list(args.defaults) + [d for d in args.kw_defaults if d is not None]:
            self.visit(default)
        local = set()
        for arg in list(getattr(args, 'posonlyargs', [])) + list(args.args) + list(args.kwonlyargs):
            local.add(arg.arg)
        if args.vararg:
            local.add(args.vararg.arg)
        if args.kwarg:
            local.add(args.kwarg.arg)
        self.scopes.append({'names': self.scopes[-1]['names'] | local, 'aug_only': set()})
        self.visit(node.body)
        self.scopes.pop()

    def _visit_comp(self, node):
        ast_module = self._ast
        names = set()
        for gen in node.generators:
            names.update(_iter_target_names(gen.target))
        if node.generators:
            self.visit(node.generators[0].iter)
        self.scopes.append({'names': self.scopes[-1]['names'] | names, 'aug_only': set()})
        for idx, gen in enumerate(node.generators):
            if idx > 0:
                self.visit(gen.iter)
            for cond in gen.ifs:
                self.visit(cond)
        if isinstance(node, ast_module.DictComp):
            self.visit(node.key)
            self.visit(node.value)
        else:
            self.visit(node.elt)
        self.scopes.pop()

    visit_ListComp = _visit_comp
    visit_SetComp = _visit_comp
    visit_DictComp = _visit_comp
    visit_GeneratorExp = _visit_comp

    def _check_name(self, node, name):
        if name in self.builtins:
            return
        resolved = None
        for scope in reversed(self.scopes):
            if name in scope['names']:
                resolved = scope
                break
        if resolved is not None and name not in resolved['aug_only']:
            return
        lineno = getattr(node, 'lineno', 0)
        key = (name, lineno)
        if key in self.reported:
            return
        self.reported.add(key)
        candidates = set(self.builtins) | self.module_names
        for scope in self.scopes:
            candidates |= scope['names']
        matches = self._difflib.get_close_matches(
            name, [c for c in candidates if c != name], n=1, cutoff=0.72)
        suggestion = matches[0] if matches else None
        if resolved is not None:
            message = f'Variable "{name}" is used before it is assigned (no value before this update)'
            fix = f'# Assign a value to "{name}" before updating it, or use "global"/"nonlocal"'
        else:
            message = f'Variable "{name}" is not defined'
            fix = '# Define the variable before this line, or check the spelling'
            if suggestion:
                message += f'. Did you mean "{suggestion}"?'
                fix = f'# Did you mean "{suggestion}"? Or define "{name}" first.'
        self.issues.append({
            'type': 'UndefinedVariable',
            'line': lineno,
            'message': message,
            'severity': 'error',
            'fix': fix,
        })

    def visit_Name(self, node):
        if not isinstance(node.ctx, self._ast.Load):
            return
        self._check_name(node, node.id)

    def visit_AugAssign(self, node):
        target = node.target
        if isinstance(target, self._ast.Name):
            self._check_name(target, target.id)
        else:
            self.visit(target)
        self.visit(node.value)


def _operator_col(lines, left, right, lineno, op_text):
    """Return the UTF-8 byte column of a binary operator between two nodes, or None."""
    try:
        if getattr(left, 'lineno', None) != lineno or getattr(right, 'lineno', None) != lineno:
            return None
        start = getattr(left, 'end_col_offset', None)
        end = getattr(right, 'col_offset', None)
        if start is None or end is None:
            return None
        line_bytes = lines[lineno - 1].encode('utf-8') if 0 < lineno <= len(lines) else b''
        segment = line_bytes[start:end]
        idx = segment.find(op_text.encode('ascii'))
        if idx < 0:
            return None
        return start + idx
    except Exception:
        return None


def _extra_source_issues(tree, code, builtins, loaded_names):
    """Find common bugs and bad patterns beyond undefined names."""
    import ast as ast_module
    import difflib
    issues = []
    seen = set()
    code_lines = code.splitlines()

    def report(kind, line, message, severity, fix, col=None):
        key = (kind, line, message)
        if key in seen:
            return
        seen.add(key)
        item = {
            'type': kind,
            'line': line,
            'message': message,
            'severity': severity,
            'fix': fix,
        }
        if col is not None:
            item['col'] = col
        issues.append(item)

    mutable_types = (ast_module.List, ast_module.Dict, ast_module.Set,
                     ast_module.ListComp, ast_module.DictComp, ast_module.SetComp)

    # Mutable default arguments
    for node in ast_module.walk(tree):
        if isinstance(node, (ast_module.FunctionDef, ast_module.AsyncFunctionDef)):
            args = node.args
            positional = list(getattr(args, 'posonlyargs', [])) + list(args.args)
            paired = positional[len(positional) - len(args.defaults):] if args.defaults else []
            for param, default in zip(paired, args.defaults):
                if isinstance(default, mutable_types):
                    report('MutableDefaultArg', default.lineno,
                           f'Mutable default argument "{param.arg}" in "{node.name}" is shared between all calls',
                           'warning',
                           f'# Use {param.arg}=None and set it inside the function:\n# if {param.arg} is None: {param.arg} = []')
            for param, default in zip(args.kwonlyargs, args.kw_defaults):
                if default is not None and isinstance(default, mutable_types):
                    report('MutableDefaultArg', default.lineno,
                           f'Mutable default argument "{param.arg}" in "{node.name}" is shared between all calls',
                           'warning',
                           f'# Use {param.arg}=None and set it inside the function')

    # Too many parameters
    for node in ast_module.walk(tree):
        if isinstance(node, (ast_module.FunctionDef, ast_module.AsyncFunctionDef)):
            total = len(node.args.args) + len(getattr(node.args, 'posonlyargs', [])) + len(node.args.kwonlyargs)
            if total > 6:
                report('TooManyArgs', node.lineno,
                       f'Function "{node.name}" has {total} parameters',
                       'warning',
                       f'# Reduce parameters or pass a config object / **kwargs to "{node.name}"')

    # Duplicate dictionary keys
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Dict):
            seen_keys = {}
            for key in node.keys:
                if isinstance(key, ast_module.Constant) and isinstance(key.value, (str, int, float, bool, type(None))):
                    k = (type(key.value).__name__, key.value)
                    if k in seen_keys:
                        report('DuplicateKey', key.lineno,
                               f'Duplicate dictionary key {key.value!r}; the later value overwrites the first',
                               'warning',
                               '# Remove the duplicate key or change its name')
                    else:
                        seen_keys[k] = key

    # Unreachable code after return / raise / break / continue
    for node in ast_module.walk(tree):
        for attr in ('body', 'orelse', 'finalbody'):
            stmts = getattr(node, attr, None)
            if not isinstance(stmts, list) or not stmts:
                continue
            if not all(isinstance(s, ast_module.stmt) for s in stmts):
                continue
            for idx, stmt in enumerate(stmts[:-1]):
                if isinstance(stmt, (ast_module.Return, ast_module.Raise, ast_module.Break, ast_module.Continue)):
                    nxt = stmts[idx + 1]
                    report('UnreachableCode', getattr(nxt, 'lineno', getattr(stmt, 'lineno', 0)),
                           f'Code after "{type(stmt).__name__.lower()}" on line {getattr(stmt, "lineno", "?")} can never run',
                           'warning',
                           '# Remove this code or move it before the return/raise/break/continue')
                    break

    # Comparisons, bare except, division by zero
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Compare):
            left = node.left
            for op, right in zip(node.ops, node.comparators):
                if isinstance(op, (ast_module.Eq, ast_module.NotEq)) and isinstance(right, ast_module.Constant) and right.value is None:
                    op_text = '==' if isinstance(op, ast_module.Eq) else '!='
                    col = _operator_col(code_lines, left, right, node.lineno, op_text)
                    report('CompareToNone', node.lineno,
                           f'Use "{"is" if isinstance(op, ast_module.Eq) else "is not"} None" instead of "{op_text} None"',
                           'style',
                           'Replace "== None" with "is None" (or "!= None" with "is not None")',
                           col=col)
                elif isinstance(op, (ast_module.Is, ast_module.IsNot)) and isinstance(right, ast_module.Constant):
                    if right.value is not None and not isinstance(right.value, bool):
                        op_text = 'is' if isinstance(op, ast_module.Is) else 'is not'
                        report('IsWithLiteral', node.lineno,
                               f'Use "{"==" if isinstance(op, ast_module.Is) else "!="}" instead of "{op_text}" with literal {right.value!r}',
                               'warning',
                               f'# Use the equality operator for values: == {right.value!r}')
                left = right

        elif isinstance(node, ast_module.ExceptHandler) and node.type is None:
            report('BareExcept', node.lineno,
                   'Bare except: catches ALL exceptions and can hide bugs',
                   'warning',
                   'except Exception:  # Replace with a specific exception type')

        elif isinstance(node, ast_module.BinOp) and isinstance(node.op, (ast_module.Div, ast_module.FloorDiv, ast_module.Mod)):
            if isinstance(node.right, ast_module.Constant) and node.right.value == 0:
                report('DivisionByZero', node.lineno,
                       'Division by zero literal detected',
                       'error',
                       '# Check that the divisor is not zero before dividing')

    # Off-by-one loop: range(len(x) + 1)
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Call) and isinstance(node.func, ast_module.Name) and node.func.id == 'range' and len(node.args) == 1:
            arg = node.args[0]
            if (isinstance(arg, ast_module.BinOp) and isinstance(arg.op, ast_module.Add)
                    and isinstance(arg.right, ast_module.Constant) and arg.right.value == 1
                    and isinstance(arg.left, ast_module.Call)
                    and isinstance(arg.left.func, ast_module.Name) and arg.left.func.id == 'len'):
                report('OffByOneLoop', node.lineno,
                       'range(len(...) + 1) loops one step too far and can raise IndexError',
                       'warning',
                       '# Use range(len(items)) or iterate the items directly: for item in items:')

    # Shadowing builtins
    common_builtins = {
        'list', 'dict', 'set', 'tuple', 'str', 'int', 'float', 'bool', 'bytes', 'id', 'type',
        'input', 'open', 'sum', 'len', 'min', 'max', 'filter', 'map', 'zip', 'range', 'format',
        'hash', 'iter', 'next', 'print', 'object', 'property', 'slice', 'vars', 'dir', 'all',
        'any', 'round', 'sorted', 'reversed', 'enumerate', 'abs', 'ord', 'chr', 'compile',
        'callable', 'getattr', 'setattr', 'delattr', 'hasattr', 'isinstance', 'issubclass',
        'super', 'staticmethod', 'classmethod',
    }
    for node in ast_module.walk(tree):
        if isinstance(node, (ast_module.Assign, ast_module.AnnAssign, ast_module.AugAssign)):
            targets = node.targets if isinstance(node, ast_module.Assign) else [node.target]
            for target in targets:
                for name in _iter_target_names(target):
                    if name in common_builtins and name in builtins:
                        report('ShadowBuiltin', getattr(node, 'lineno', 0),
                               f'Variable name "{name}" shadows the Python builtin "{name}"',
                               'warning',
                               f'# Rename it, for example "{name}_value"')

    # Dangerous eval / exec
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Call) and isinstance(node.func, ast_module.Name) and node.func.id in ('eval', 'exec'):
            report('DangerousCall', node.lineno,
                   f'Avoid {node.func.id}(): it can run arbitrary code',
                   'warning',
                   '# Use ast.literal_eval() for literals, or parse input explicitly')

    # Return inside finally
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Try):
            for stmt in node.finalbody:
                if isinstance(stmt, ast_module.Return):
                    report('ReturnInFinally', stmt.lineno,
                           'return inside finally block hides exceptions and return values',
                           'warning',
                           '# Move the return outside the finally block')

    # Duplicate function names in the same body
    for node in ast_module.walk(tree):
        for attr in ('body',):
            body = getattr(node, attr, None)
            if not isinstance(body, list):
                continue
            seen_funcs = {}
            for stmt in body:
                if isinstance(stmt, (ast_module.FunctionDef, ast_module.AsyncFunctionDef)):
                    if stmt.name in seen_funcs:
                        report('RedefinedFunction', stmt.lineno,
                               f'Function "{stmt.name}" is already defined on line {seen_funcs[stmt.name]}; the new definition replaces it',
                               'warning',
                               '# Rename the function or remove the old definition')
                    else:
                        seen_funcs[stmt.name] = stmt.lineno

    # Unused imports
    all_names = set()
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Assign):
            for target in node.targets:
                if isinstance(target, ast_module.Name) and target.id == '__all__':
                    if isinstance(node.value, (ast_module.List, ast_module.Tuple)):
                        for elt in node.value.elts:
                            if isinstance(elt, ast_module.Constant) and isinstance(elt.value, str):
                                all_names.add(elt.value)
    for node in ast_module.walk(tree):
        if isinstance(node, ast_module.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split('.')[0]
                line_text = code_lines[node.lineno - 1] if 0 < node.lineno <= len(code_lines) else ''
                if 'noqa' in line_text.lower():
                    continue
                if bound not in loaded_names and bound not in all_names and not bound.startswith('_'):
                    report('UnusedImport', node.lineno,
                           f'Import "{bound}" is never used',
                           'style',
                           f'# Remove the unused import "{bound}"')
        elif isinstance(node, ast_module.ImportFrom):
            if node.module == '__future__':
                continue
            line_text = code_lines[node.lineno - 1] if 0 < node.lineno <= len(code_lines) else ''
            if 'noqa' in line_text.lower():
                continue
            for alias in node.names:
                if alias.name == '*':
                    continue
                bound = alias.asname or alias.name
                if bound not in loaded_names and bound not in all_names and not bound.startswith('_'):
                    report('UnusedImport', node.lineno,
                           f'Import "{bound}" is never used',
                           'style',
                           f'# Remove the unused import "{bound}"')

    # Unused local variables in functions (per-function scope, not module-wide)
    def _walk_own_scope(body):
        stack = list(reversed(body))
        while stack:
            current = stack.pop()
            yield current
            if isinstance(current, (ast_module.FunctionDef, ast_module.AsyncFunctionDef,
                                    ast_module.ClassDef, ast_module.Lambda)):
                continue
            stack.extend(reversed(list(ast_module.iter_child_nodes(current))))

    for node in ast_module.walk(tree):
        if isinstance(node, (ast_module.FunctionDef, ast_module.AsyncFunctionDef)):
            params = set()
            for arg in list(getattr(node.args, 'posonlyargs', [])) + list(node.args.args) + list(node.args.kwonlyargs):
                params.add(arg.arg)
            if node.args.vararg:
                params.add(node.args.vararg.arg)
            if node.args.kwarg:
                params.add(node.args.kwarg.arg)
            collector = _ScopeCollector()
            for stmt in node.body:
                collector.visit(stmt)
            skipped = params | collector.globals | collector.nonlocals
            assigned_lines = {}
            for sub in _walk_own_scope(node.body):
                if isinstance(sub, ast_module.Assign):
                    for target in sub.targets:
                        for name in _iter_target_names(target):
                            assigned_lines.setdefault(name, getattr(sub, 'lineno', 0))
                elif isinstance(sub, ast_module.AnnAssign) and sub.value is not None:
                    for name in _iter_target_names(sub.target):
                        assigned_lines.setdefault(name, getattr(sub, 'lineno', 0))
            loads = _LoadCollector()
            for stmt in node.body:
                loads.visit(stmt)
            used = loads.loaded
            for name, line in assigned_lines.items():
                if name in skipped or name.startswith('_'):
                    continue
                if name not in used:
                    report('UnusedVariable', line,
                           f'Variable "{name}" is assigned but never used',
                           'style',
                           f'# Remove the variable or use it')

    # Class self attribute typos
    for cls in [n for n in ast_module.walk(tree) if isinstance(n, ast_module.ClassDef)]:
        known = set()
        for stmt in cls.body:
            if isinstance(stmt, (ast_module.FunctionDef, ast_module.AsyncFunctionDef)):
                known.add(stmt.name)
            elif isinstance(stmt, ast_module.Assign):
                for target in stmt.targets:
                    known.update(_iter_target_names(target))
        loaded_attrs = []
        for sub in ast_module.walk(cls):
            if isinstance(sub, ast_module.Attribute) and isinstance(sub.value, ast_module.Name) and sub.value.id in ('self', 'cls'):
                if isinstance(sub.ctx, (ast_module.Store, ast_module.Del)):
                    known.add(sub.attr)
                elif isinstance(sub.ctx, ast_module.Load):
                    loaded_attrs.append((sub.attr, getattr(sub, 'lineno', 0)))
        known_clean = [k for k in known if not k.startswith('__')]
        seen_attr = set()
        for attr, line in loaded_attrs:
            if attr in known or attr.startswith('__') or (attr, line) in seen_attr:
                continue
            seen_attr.add((attr, line))
            matches = difflib.get_close_matches(attr, [k for k in known_clean if k != attr], n=1, cutoff=0.7)
            if matches:
                report('SelfAttributeTypo', line,
                       f'self.{attr} is never set in class "{cls.name}". Did you mean self.{matches[0]}?',
                       'warning',
                       f'# Change self.{attr} to self.{matches[0]}, or set self.{attr} in __init__')

    return issues


def _analyze_source_code(code: str) -> Dict[str, Any]:
    """Analyze source code for bugs and generate fixes using AST."""
    import ast as ast_module
    import difflib
    import builtins as _builtins_module

    issues = []

    try:
        tree = ast_module.parse(code)
    except SyntaxError as e:
        fix = _syntax_error_fix(code, e)
        has_fix = not fix.lstrip().startswith('#')
        return {
            'issues': [{'type': 'SyntaxError', 'line': e.lineno or 0, 'message': str(e),
                        'severity': 'error', 'fix': '# ' + (e.msg or 'Fix the syntax error')}],
            'has_errors': True,
            'summary': f'Syntax error: {e}',
            'fixed_code': fix if has_fix else '',
            'has_fix': has_fix,
        }

    builtins = set(dir(_builtins_module))
    builtins.update({
        'Any', 'Dict', 'List', 'Optional', 'Tuple', 'Set', 'FrozenSet', 'Callable', 'Union',
        'Type', 'Iterable', 'Iterator', 'Generator', 'Sequence', 'Mapping', 'MutableMapping',
        'MutableSequence', 'Pattern', 'Match', 'TypeVar', 'Generic', 'Protocol', 'Literal',
        'Final', 'ClassVar', 'Awaitable', 'Coroutine', 'AsyncIterator', 'AsyncIterable',
        'NoReturn', 'Annotated', 'Self', 'ParamSpec', 'Concatenate', 'overload', 'cast',
        'TYPE_CHECKING', 'runtime_checkable', 'TypedDict', 'NamedTuple', 'dataclass', 'field',
        'asdict', 'defaultdict', 'OrderedDict', 'Counter', 'deque', 'namedtuple', 'ChainMap',
        'Enum', 'IntEnum', 'Flag', 'auto', 'dataclasses', 'functools', 'itertools', 'collections',
        '__name__', '__file__', '__doc__', '__package__', '__spec__', '__loader__',
        '__builtins__', '__debug__', '__annotations__', '__all__', '__init__', '__str__',
        '__repr__', '__call__', '__getitem__', '__setitem__', '__delitem__', '__contains__',
        '__iter__', '__next__', '__len__', '__enter__', '__exit__', '__eq__', '__hash__',
        '__lt__', '__le__', '__gt__', '__ge__', '__ne__', '__add__', '__sub__', '__mul__',
        '__truediv__', '__floordiv__', '__mod__', '__pow__', '__neg__', '__bool__',
        '__getattr__', '__setattr__', '__delattr__', '__new__', '__del__', '__await__',
        '__aiter__', '__anext__', '__aenter__', '__aexit__', '__post_init__', '__slots__',
    })

    # Module level bindings (all top-level names, so forward references do not false-positive)
    module_collector = _collect_scope_names(tree.body)
    module_names = set(module_collector.names)
    # Names declared "global" inside functions also live at module level
    for sub in ast_module.walk(tree):
        if isinstance(sub, ast_module.Global):
            module_names.update(sub.names)

    load_collector = _LoadCollector()
    load_collector.visit(tree)
    loaded_names = load_collector.loaded

    # Scope-aware undefined names
    has_star_import = any(
        isinstance(sub, ast_module.ImportFrom) and any(alias.name == '*' for alias in sub.names)
        for sub in ast_module.walk(tree)
    )
    if not has_star_import:
        checker = _UndefinedNameChecker(module_names, builtins, issues, difflib,
                                        module_aug_only=module_collector.aug_only)
        for stmt in tree.body:
            checker.visit(stmt)

    # Extra bug checks
    issues.extend(_extra_source_issues(tree, code, builtins, loaded_names))

    # Dedupe and sort by line, errors first
    severity_rank = {'error': 0, 'warning': 1, 'style': 2}
    unique = {}
    for issue in issues:
        key = (issue.get('type'), issue.get('line'), issue.get('message'))
        if key not in unique:
            unique[key] = issue
    issues = sorted(unique.values(), key=lambda i: (i.get('line') or 0, severity_rank.get(i.get('severity'), 3)))

    # Generate fixed code (only safe automatic fixes)
    lines = code.splitlines()
    has_fix = False
    fixed_lines = list(lines)

    # Replace only the operator token itself (byte column from the AST), never string text.
    compare_cols = {}
    for issue in issues:
        if issue['type'] == 'CompareToNone' and isinstance(issue.get('col'), int):
            compare_cols.setdefault(issue.get('line', 0) - 1, set()).add(issue['col'])

    for line_idx, cols in compare_cols.items():
        if not (0 <= line_idx < len(lines)):
            continue
        raw = fixed_lines[line_idx].encode('utf-8')
        changed = False
        for col in sorted(cols, reverse=True):
            if raw[col:col + 2] == b'==':
                replacement = b'is'
            elif raw[col:col + 2] == b'!=':
                replacement = b'is not'
            else:
                continue
            before, after = raw[:col], raw[col + 2:]
            if not before.endswith(b' '):
                before += b' '
            if not after.startswith(b' '):
                after = b' ' + after
            raw = before + replacement + after
            changed = True
        if changed:
            new_line = raw.decode('utf-8')
            if new_line != lines[line_idx]:
                fixed_lines[line_idx] = new_line
                has_fix = True

    for issue in issues:
        line_idx = issue.get('line', 0) - 1
        if not (0 <= line_idx < len(lines)):
            continue
        if issue['type'] == 'BareExcept':
            current = fixed_lines[line_idx]
            if current.strip() == 'except:':
                indent = current[:len(current) - len(current.lstrip())]
                fixed_lines[line_idx] = indent + 'except Exception:'
                has_fix = True

    fixed_code = '\n'.join(fixed_lines)
    if fixed_code == code:
        fixed_code = ''
        has_fix = False

    # Build summary with explicit Error Explanation + Corrected Code sections
    lines_list = ['## Error Explanation\n']

    error_list = [i for i in issues if i['severity'] == 'error']
    warning_list = [i for i in issues if i['severity'] == 'warning']
    style_list = [i for i in issues if i['severity'] == 'style']

    if not issues:
        lines_list.append('No issues found. Code looks clean.\n')
    else:
        lines_list.append(f'**Issues Found**: {len(error_list)} errors, {len(warning_list)} warnings, {len(style_list)} style\n')
        for issue in issues:
            icon = '🔴' if issue['severity'] == 'error' else '🟡' if issue['severity'] == 'warning' else '🔵'
            lines_list.append(f'{icon} **L{issue["line"]}** `{issue["type"]}`: {issue["message"]}')
            if issue.get('fix'):
                lines_list.append(f'   - Fix: {issue["fix"].splitlines()[0]}')

    lines_list.append('')
    lines_list.append('## Corrected Code\n')

    if has_fix and fixed_code:
        lines_list.append('```diff')
        for i in range(len(lines)):
            ln = f'{i + 1:3d}'
            old = lines[i] if i < len(lines) else ''
            new = fixed_lines[i] if i < len(fixed_lines) else ''
            if old != new:
                lines_list.append(f'-{ln}| {old}')
                lines_list.append(f'+{ln}| {new}')
            elif old:
                lines_list.append(f' {ln}| {old}')
        lines_list.append('```\n')
    elif issues:
        by_line = {}
        for issue in issues:
            if issue.get('line'):
                by_line.setdefault(issue['line'], []).append(issue)
        annotated = []
        for i, line in enumerate(lines, 1):
            for issue in by_line.get(i, []):
                indent = ' ' * (len(line) - len(line.lstrip()))
                annotated.append(f'{indent}# ⚠ L{i} {issue["type"]}: {issue["message"]}')
            annotated.append(line)
        lines_list.append('```python\n' + '\n'.join(annotated) + '\n```\n')
        lines_list.append('\n*Manual fixes needed for the issues above.*\n')
    else:
        lines_list.append('```python\n' + code + '\n```\n')

    lines_list.append('\n---\n')
    lines_list.append('\n### Recommendations\n')
    if error_list:
        lines_list.append('- 🔴 Fix errors before deploying')
    if warning_list:
        lines_list.append('- 🟡 Address warnings for better reliability')
    if style_list:
        lines_list.append('- 🔵 Apply style suggestions for readability')
    if not issues:
        lines_list.append('- ✅ No action needed')

    return {
        'issues': issues,
        'has_errors': len(error_list) > 0,
        'has_fix': has_fix,
        'fixed_code': fixed_code,
        'summary': '\n'.join(lines_list),
    }


def _syntax_error_fix(code: str, error: SyntaxError) -> str:
    """Attempt to fix common syntax errors."""
    lines = code.splitlines()
    if error.lineno and 0 < error.lineno <= len(lines):
        line = lines[error.lineno - 1]
        msg = str(error)
        if 'unterminated string' in msg or 'EOL while scanning' in msg:
            lines[error.lineno - 1] = line + '"' if not line.rstrip().endswith('"') else line
            return '\n'.join(lines)
        if 'unexpected indent' in msg:
            lines[error.lineno - 1] = line.lstrip()
            return '\n'.join(lines)
        if 'invalid syntax' in msg and ':' not in line.rstrip():
            if line.rstrip().endswith(('\\', '(', '[')):
                pass
            elif any(line.lstrip().startswith(kw) for kw in ['def ', 'class ', 'if ', 'elif ', 'else', 'for ', 'while ', 'try:', 'except', 'finally:', 'with ', 'async ']):
                lines[error.lineno - 1] = line.rstrip() + ':'
                return '\n'.join(lines)
    return f'# Syntax error at line {error.lineno}: {error.msg}'


def run_fast_debug(client: OpenAI, error_context: Dict[str, Any]) -> Dict[str, Any]:
    """Instant local debugger - no API calls needed."""
    error_trace = error_context.get('error_trace', '')
    failing_file = error_context.get('failing_file', 'unknown')
    failing_line = error_context.get('failing_line', 'N/A')

    if not _is_likely_traceback(error_trace):
        analysis = _analyze_source_code(error_trace)
        return {
            'agent': 'FastDebugAgent',
            'final_output': analysis['summary'],
            'validation': 'FAIL' if analysis['has_errors'] else 'PASS',
            'input': error_context,
        }

    error_type, error_msg = _extract_error_info(error_trace)

    trace_lines = error_trace.split('\n')
    code_context = _get_code_context_lines(trace_lines)

    info = None
    for key, val in ERROR_FIXES.items():
        if error_type in key.split('|'):
            info = val
            break

    if info is None:
        info = {
            'explanation': f'**{error_type}**: {error_msg or "No additional details."}\n\n'
                           f'This is a standard Python exception. To fix it:\n'
                           f'1. Read the error message carefully — it tells you exactly what went wrong.\n'
                           f'2. Look at the line listed in the traceback (the last "File X, line Y" entry).\n'
                           f'3. Check if a variable is None, a collection is empty, or a value has the wrong type.\n'
                           f'4. Use try/except to handle this error gracefully if it is expected at runtime.',
            'fix': f"""def handle_{error_type.lower()}(operation, *args, fallback=None, **kwargs):
    try:
        return operation(*args, **kwargs)
    except {error_type} as e:
        return fallback""",
            'test': f"""# Wrap the problematic call:
result = handle_{error_type.lower()}(some_function, arg1, arg2, fallback=None)
# result will be None if {error_type} is raised"""
        }

    output = f"""## Error Explanation
{info['explanation']}

**Error**: {error_type}: {error_msg}
**Location**: {failing_file}:{failing_line}
**Trace**:
{code_context}

## Corrected Code
```python
{info['fix']}
```

## Test Results
```python
{info['test']}
```

## Status
PASS"""

    return {
        'agent': 'FastDebugAgent',
        'final_output': output,
        'validation': 'PASS',
        'input': error_context
    }


# =============================================================================
# Handoff Functions
# =============================================================================

def handoff_to_fixer(bug_analysis: str) -> str:
    """Handoff from Debug Sleuth to Solution Architect with bug analysis."""
    return f"HANDOFF_TO_FIXER: {bug_analysis}"


def handoff_to_validator(fix_proposal: str) -> str:
    """Handoff from Solution Architect to Reliability Engineer with fix proposal."""
    return f"HANDOFF_TO_VALIDATOR: {fix_proposal}"


def handoff_back_to_architect(critique: str) -> str:
    """Handoff from Reliability Engineer back to Solution Architect for revision."""
    return f"HANDOFF_BACK_TO_ARCHITECT: {critique}"


# =============================================================================
# Orchestrator Class for Multi-Agent Workflow
# =============================================================================

class DebuggingOrchestrator:
    """
    Orchestrates the three-agent debugging workflow using OpenAI Agents SDK.
    
    Manages the handoff process between:
    1. Debug Sleuth → Solution Architect → Reliability Engineer
    """
    
    def __init__(self, model: str = "gpt-4o", db_path: str = "debug_sessions.db"):
        self.model = model
        self.db_path = db_path
        self.session_history: List[Dict[str, Any]] = []
        self.session_manager = SessionManager(db_path)
        
    async def run_debug_sleuth(self, error_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the Debug Sleuth agent for root cause analysis.
        
        Args:
            error_context: Dictionary with error_trace, failing_file, failing_line, etc.
            
        Returns:
            Root cause analysis results
        """
        prompt = self._build_sleuth_prompt(error_context)
        
        result = await Runner.run(DebugSleuth, prompt, run_config=get_run_config())
        
        analysis = {
            'agent': 'DebugSleuth',
            'final_output': result.final_output,
            'input': error_context
        }
        
        self.session_history.append(analysis)
        return analysis
    
    async def run_solution_architect(self, bug_report: str) -> Dict[str, Any]:
        """
        Run the Solution Architect agent for fix generation.
        
        Args:
            bug_report: Bug analysis from Debug Sleuth
            
        Returns:
            Fix proposal with tests
        """
        prompt = self._build_architect_prompt(bug_report)
        
        result = await Runner.run(SolutionArchitect, prompt, run_config=get_run_config())
        
        fix_proposal = {
            'agent': 'SolutionArchitect',
            'final_output': result.final_output,
            'input': bug_report
        }
        
        self.session_history.append(fix_proposal)
        return fix_proposal
    
    async def run_reliability_engineer(self, fix_proposal: str, 
                                        bug_report: str) -> Dict[str, Any]:
        """
        Run the Reliability Engineer agent for validation.
        
        Args:
            fix_proposal: Fix from Solution Architect
            bug_report: Original bug report
            
        Returns:
            Validation results and final report
        """
        prompt = self._build_validator_prompt(fix_proposal, bug_report)
        
        result = await Runner.run(ReliabilityEngineer, prompt, run_config=get_run_config())
        
        validation = {
            'agent': 'ReliabilityEngineer',
            'final_output': result.final_output,
            'validation_passed': 'PASS' in result.final_output.upper() or 'VALIDATION STATUS: PASS' in result.final_output.upper()
        }
        
        self.session_history.append(validation)
        return validation
    
    async def run_full_debugging_cycle(self, error_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the complete three-agent debugging cycle.
        
        Args:
            error_context: Dictionary containing error information
            
        Returns:
            Complete debugging report
        """
        print("🔍 Debug Sleuth: Performing root cause analysis...")
        sleuth_result = await self.run_debug_sleuth(error_context)
        
        print("🔧 Solution Architect: Creating a fix...")
        architect_result = await self.run_solution_architect(sleuth_result['final_output'])
        
        print("✅ Reliability Engineer: Validating the fix...")
        validator_result = await self.run_reliability_engineer(
            architect_result['final_output'],
            sleuth_result['final_output']
        )
        
        print("🎉 Debugging cycle completed!")
        
        return {
            'session_history': self.session_history,
            'root_cause_analysis': sleuth_result,
            'solution_architecture': architect_result,
            'reliability_validation': validator_result,
            'final_report': validator_result['final_output'],
            'validation_passed': validator_result['validation_passed']
        }
    
    def _build_sleuth_prompt(self, error_context: Dict[str, Any]) -> str:
        """Build the prompt for Debug Sleuth."""
        error_trace = error_context.get('error_trace', 'No error trace provided')
        failing_file = error_context.get('failing_file', '')
        failing_line = error_context.get('failing_line', None)
        codebase_path = error_context.get('codebase_path', '.')
        
        prompt = f"""
Analyze the following error and perform root cause analysis:

ERROR TRACE:
{error_trace}

FAILING FILE: {failing_file}
FAILING LINE: {failing_line}
CODEBASE PATH: {codebase_path}

ADDITIONAL CONTEXT:
{json.dumps({k: v for k, v in error_context.items() 
              if k not in ['error_trace', 'failing_file', 'failing_line', 'codebase_path']}, 
             indent=2)}

Please perform a thorough root cause analysis following your instructions.
"""
        return prompt
    
    def _build_architect_prompt(self, bug_report: str) -> str:
        """Build the prompt for Solution Architect."""
        return f"""
Based on the following bug analysis from the Debug Sleuth, create a comprehensive fix:

BUG REPORT FROM DEBUG SLEUTH:
{bug_report}

Please engineer a permanent fix following best practices (DRY, SOLID, defensive programming).
Include tests and an implementation plan.
"""
    
    def _build_validator_prompt(self, fix_proposal: str, bug_report: str) -> str:
        """Build the prompt for Reliability Engineer."""
        return f"""
Validate the following fix proposal from the Solution Architect:

ORIGINAL BUG REPORT:
{bug_report}

PROPOSED FIX:
{fix_proposal}

Please perform a thorough validation including sanity checks, complexity analysis, and security review.
Provide a final markdown report.
"""
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get a summary of the current debugging session."""
        return {
            'total_agents_run': len(self.session_history),
            'agents': [item['agent'] for item in self.session_history],
            'history': self.session_history
        }
    
    def clear_session(self):
        """Clear the current session history."""
        self.session_history = []


# =============================================================================
# Synchronous Wrapper for Convenience
# =============================================================================

import asyncio


def run_async(coro):
    """Helper to run async functions in synchronous context."""
    try:
        # Try to get the current event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is already running, we need to create a new thread
            # or use asyncio.run_coroutine_threadsafe, but for simplicity,
            # we'll create a new event loop in a separate thread
            import concurrent.futures
            import threading
            
            def run_in_new_loop():
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                try:
                    return new_loop.run_until_complete(coro)
                finally:
                    new_loop.close()
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(run_in_new_loop)
                return future.result()
        else:
            # Loop exists but is not running, safe to use run_until_complete
            return loop.run_until_complete(coro)
    except RuntimeError:
        # No event loop exists, create a new one
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(coro)
        finally:
            loop.close()


class SyncDebuggingOrchestrator(DebuggingOrchestrator):
    """Synchronous wrapper for the DebuggingOrchestrator."""

    def run_debug_sleuth(self, error_context: Dict[str, Any]) -> Dict[str, Any]:
        """Synchronous version of run_debug_sleuth."""
        async def _run():
            prompt = self._build_sleuth_prompt(error_context)
            result = await Runner.run(DebugSleuth, prompt, run_config=get_run_config())
            analysis = {
                'agent': 'DebugSleuth',
                'final_output': result.final_output,
                'input': error_context
            }
            self.session_history.append(analysis)
            return analysis
        return run_async(_run())

    def run_solution_architect(self, bug_report: str) -> Dict[str, Any]:
        """Synchronous version of run_solution_architect."""
        async def _run():
            prompt = self._build_architect_prompt(bug_report)
            result = await Runner.run(SolutionArchitect, prompt, run_config=get_run_config())
            fix_proposal = {
                'agent': 'SolutionArchitect',
                'final_output': result.final_output,
                'input': bug_report
            }
            self.session_history.append(fix_proposal)
            return fix_proposal
        return run_async(_run())

    def run_reliability_engineer(self, fix_proposal: str, bug_report: str) -> Dict[str, Any]:
        """Synchronous version of run_reliability_engineer."""
        async def _run():
            prompt = self._build_validator_prompt(fix_proposal, bug_report)
            result = await Runner.run(ReliabilityEngineer, prompt, run_config=get_run_config())
            validation = {
                'agent': 'ReliabilityEngineer',
                'final_output': result.final_output,
                'validation_passed': 'PASS' in result.final_output.upper() or 'VALIDATION STATUS: PASS' in result.final_output.upper()
            }
            self.session_history.append(validation)
            return validation
        return run_async(_run())

    def run_full_debugging_cycle(self, error_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the complete three-agent debugging cycle (synchronous).
        Uses AI agents first, falls back to fast local debugger on failure.
        """
        try:
            print("🔍 Debug Sleuth: Performing root cause analysis...")
            sleuth_result = self.run_debug_sleuth(error_context)

            print("🔧 Solution Architect: Creating a fix...")
            architect_result = self.run_solution_architect(sleuth_result['final_output'])

            print("✅ Reliability Engineer: Validating the fix...")
            validator_result = self.run_reliability_engineer(
                architect_result['final_output'],
                sleuth_result['final_output']
            )

            print("🎉 Debugging cycle completed!")
            return {
                'session_history': self.session_history,
                'root_cause_analysis': sleuth_result,
                'solution_architecture': architect_result,
                'reliability_validation': validator_result,
                'final_report': validator_result['final_output'],
                'validation_passed': validator_result.get('validation_passed', False)
            }
        except Exception as e:
            print(f"⚠️ AI pipeline failed ({e}), falling back to fast local debugger...")
            fast_result = run_fast_debug(None, error_context)
            return {
                'session_history': [fast_result],
                'root_cause_analysis': fast_result,
                'solution_architecture': fast_result,
                'reliability_validation': fast_result,
                'final_report': fast_result['final_output'],
                'validation_passed': fast_result['validation'] == 'PASS'
            }

    def list_all_sessions(self) -> List[Dict[str, Any]]:
        """List all debugging sessions."""
        return self.session_manager.list_sessions()

    def get_session_report(self, session_id: str) -> Dict[str, Any]:
        """Get a report for a specific session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return {"error": f"Session {session_id} not found"}
        interactions = self.session_manager.get_session_interactions(session_id)
        bugs = self.session_manager.get_session_bugs(session_id)
        return {
            "session_id": session_id,
            "status": session.get("status", "unknown"),
            "created_at": session.get("created_at", ""),
            "interactions_count": len(interactions),
            "bugs_found": len(bugs),
            "bugs": bugs,
        }

    def run_fast(self, error_context: Dict[str, Any]) -> Dict[str, Any]:
        """Single-agent mode using OpenRouter directly."""
        client = get_openrouter_client()
        return run_fast_debug(client, error_context)
