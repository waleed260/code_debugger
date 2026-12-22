"""
Multi-language error explainer.

Works without any LLM/API call. For any error output and any source file it
answers three questions:

1. What error is this, and where did it happen (file:line)?
2. Why did it happen?
3. What is the fix (with a code example) and how to prevent it?

Supported languages: Python, JavaScript/TypeScript, Java, Go, Rust, C/C++,
C#, PHP, Ruby, SQL, Bash/shell. Unknown languages and unknown error types
still get a useful explanation from message keyword heuristics.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class ErrorExplanation:
    language: str
    error_type: str
    message: str
    file: str = ""
    line: Optional[int] = None
    column: Optional[int] = None
    code_snippet: str = ""
    why: str = ""
    fix: str = ""
    prevention: str = ""
    confidence: str = "medium"  # high | medium | low
    matched_rule: bool = False
    raw_trace: str = field(default="", repr=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "language": self.language,
            "error_type": self.error_type,
            "message": self.message,
            "file": self.file,
            "line": self.line,
            "column": self.column,
            "code_snippet": self.code_snippet,
            "why": self.why,
            "fix": self.fix,
            "prevention": self.prevention,
            "confidence": self.confidence,
            "matched_rule": self.matched_rule,
        }

    def to_markdown(self) -> str:
        loc = self.file or "unknown file"
        if self.line is not None:
            loc += f":{self.line}"
            if self.column is not None:
                loc += f":{self.column}"
        err = self.error_type + (f": {self.message}" if self.message else "")

        parts = [
            "## Error Explanation",
            f"**Language:** {self.language}",
            f"**Error:** `{err}`",
            f"**Location:** `{loc}`",
        ]
        if self.code_snippet:
            parts += ["", "**Code at the failing line:**", "```" + _fence_lang(self.language), self.code_snippet, "```"]
        parts += [
            "",
            "### Why it happened",
            self.why or "No specific rule matched this error.",
            "",
            "### What to do to fix it",
            self.fix or "Read the error message and inspect the failing line.",
            "",
            "### How to prevent it",
            self.prevention or "Handle expected error cases explicitly and add a test for them.",
        ]
        return "\n".join(parts)


# ---------------------------------------------------------------------------
# Language detection and parsing
# ---------------------------------------------------------------------------

EXT_LANGUAGE = {
    ".py": "python", ".pyw": "python", ".ipynb": "python",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".java": "java", ".kt": "java", ".kts": "java",
    ".go": "go",
    ".rs": "rust",
    ".c": "c", ".h": "c", ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".hpp": "cpp",
    ".cs": "csharp",
    ".php": "php",
    ".rb": "ruby",
    ".sql": "sql",
    ".sh": "bash", ".bash": "bash", ".zsh": "bash",
    ".html": "javascript", ".htm": "javascript", ".vue": "javascript", ".svelte": "javascript",
    ".css": "css", ".scss": "css",
}

LANGUAGE_ALIASES = {
    "py": "python", "python3": "python",
    "js": "javascript", "node": "javascript", "nodejs": "javascript", "vue": "javascript",
    "ts": "typescript",
    "golang": "go", "c++": "cpp", "cplusplus": "cpp", "cs": "csharp", "c#": "csharp",
    "sh": "bash", "shell": "bash", "zsh": "bash",
    "rb": "ruby",
}


def normalize_language(language: Optional[str]) -> Optional[str]:
    if not language:
        return None
    lang = language.strip().lower()
    return LANGUAGE_ALIASES.get(lang, lang)


def _fence_lang(language: str) -> str:
    return {
        "python": "python", "javascript": "javascript", "typescript": "typescript",
        "java": "java", "go": "go", "rust": "rust", "c": "c", "cpp": "cpp",
        "csharp": "csharp", "php": "php", "ruby": "ruby", "sql": "sql",
        "bash": "bash", "css": "css",
    }.get(language, "")


def detect_language(error_trace: str, failing_file: str = "",
                    language: Optional[str] = None) -> str:
    """Detect the programming language from explicit input, file extension, or trace format."""
    lang = normalize_language(language)
    if lang:
        return lang

    ext = os.path.splitext(failing_file or "")[1].lower()
    if ext in EXT_LANGUAGE:
        return EXT_LANGUAGE[ext]

    text = error_trace or ""
    low = text.lower()

    # Python traceback
    if "traceback (most recent call last):" in low:
        return "python"
    # Java
    if "exception in thread" in low or re.search(r"\bat [\w.$]+\([\w$]+\.java:\d+\)", text):
        return "java"
    # C# stack frame
    if re.search(r"\bat .+ in .+\.cs:line \d+", text) or "system." in low and "exception" in low:
        return "csharp"
    # Go panic
    if "goroutine " in low and "panic:" in low or re.search(r"\.go:\d+", text):
        return "go"
    # Rust
    if re.search(r"error\[E\d{4}\]", text) or "thread 'main' panicked" in low or "-->" in text and ".rs:" in text:
        return "rust"
    # JS/TS node stack
    if re.search(r"\bat .+\(?[\w./\\-]+\.(?:js|ts|jsx|tsx|mjs|cjs):\d+:\d+\)?", text):
        return "javascript"
    if re.search(r"(typeerror|referenceerror|rangeerror|syntaxerror):", low) and (
        "node" in low or " at " in text or ".js" in low or ".ts" in low
    ):
        return "javascript"
    # PHP
    if re.search(r"(fatal error|parse error|warning):.* in .+\.php", low) or "php" in low and "error" in low:
        return "php"
    # Ruby
    if re.search(r"\.rb:\d+:in ", text) or re.search(r"\(nomethoderror\)|\(nameerror\)|\(argumenterror\)", low):
        return "ruby"
    # C/C++ compiler or crash
    if re.search(r"\.(?:c|cpp|cc|cxx|h|hpp):\d+:\d+: (?:error|warning):", text) or "segmentation fault" in low:
        return "cpp"
    if re.search(r"\.c:\d+:\d+:", text):
        return "c"
    # SQL
    if re.search(
        r"sqlstate|psql:|ora-\d{5}|sqlite error|syntax error at or near|"
        r"(relation|table|column|database|schema) .{0,60}(does not exist|already exists)|"
        r"violates .{0,40}constraint|duplicate key value|syntax error at end of input",
        low,
    ):
        return "sql"
    # Shell
    if re.search(r"(command not found|: line \d+:|no such file or directory)", low) and (
        "bash" in low or "sh:" in low or "/bin/" in low
    ):
        return "bash"
    # CSS
    if re.search(r"(unknown property|invalid property value|expected .* but found)", low) and "css" in low:
        return "css"

    # Python is the default of this project, but mark generic if no hint at all
    if "error" in low and re.search(r"^\w*error:", low, re.M):
        return "python"
    return "unknown"


# File/line patterns per language family
_LOC_PATTERNS = {
    "python": [
        re.compile(r'File "(?P<file>[^"]+)", line (?P<line>\d+)'),
    ],
    "javascript": [
        re.compile(r'\((?P<file>[^()\s]+\.(?:js|ts|jsx|tsx|mjs|cjs)):(?P<line>\d+):(?P<col>\d+)\)'),
        re.compile(r'at (?P<file>[^\s()]+\.(?:js|ts|jsx|tsx|mjs|cjs)):(?P<line>\d+):(?P<col>\d+)'),
        re.compile(r'(?P<file>[^\s:]+\.(?:js|ts|jsx|tsx|html)):(?P<line>\d+)(?::(?P<col>\d+))?'),
    ],
    "typescript": [],
    "java": [
        re.compile(r'\((?P<file>[\w$]+\.(?:java|kt)):(?P<line>\d+)\)'),
    ],
    "go": [
        re.compile(r'(?P<file>[^\s:]+\.go):(?P<line>\d+)(?::(?P<col>\d+))?'),
    ],
    "rust": [
        re.compile(r'-->\s*(?P<file>[^\s:]+\.rs):(?P<line>\d+):(?P<col>\d+)'),
        re.compile(r"panicked at (?P<file>[^\s:]+\.rs):(?P<line>\d+):(?P<col>\d+)"),
    ],
    "c": [
        re.compile(r'(?P<file>[^\s:]+\.(?:c|h)):(?P<line>\d+)(?::(?P<col>\d+))?:'),
    ],
    "cpp": [
        re.compile(r'(?P<file>[^\s:]+\.(?:cpp|cc|cxx|hpp|h)):(?P<line>\d+)(?::(?P<col>\d+))?:'),
    ],
    "csharp": [
        re.compile(r' in (?P<file>[^\s]+\.cs):line (?P<line>\d+)'),
        re.compile(r'\((?P<file>[^()]+\.cs):(?P<line>\d+)\)'),
    ],
    "php": [
        re.compile(r' in (?P<file>[^\s]+\.php)(?::(?P<line>\d+))?(?: on line (?P<line2>\d+))?'),
    ],
    "ruby": [
        re.compile(r'(?P<file>[^\s:]+\.rb):(?P<line>\d+):in'),
    ],
    "bash": [
        re.compile(r'(?P<file>[^\s:]+\.sh): line (?P<line>\d+):'),
        re.compile(r'(?P<file>[^\s:]+): line (?P<line>\d+):'),
    ],
}
_LOC_PATTERNS["typescript"] = _LOC_PATTERNS["javascript"]


def _first_location(error_trace: str, language: str) -> Tuple[str, Optional[int], Optional[int]]:
    patterns = _LOC_PATTERNS.get(language, [])
    # For python take the LAST "File" entry (the failing frame)
    matches: List[re.Match] = []
    for pat in patterns:
        found = list(pat.finditer(error_trace))
        if found:
            matches.extend(found)
    if not matches:
        return "", None, None
    if language == "python":
        m = matches[-1]
    else:
        m = matches[0]
    gd = m.groupdict()
    line_val = gd.get("line") or gd.get("line2")
    return m.group("file"), int(line_val) if line_val else None, (
        int(gd["col"]) if gd.get("col") else None
    )


# Error line patterns: (language, regex) -> error_type, message from groups
_ERROR_LINE_PATTERNS = {
    "python": [
        re.compile(r'^(?P<type>(?:[\w.]+\.)?[A-Z]\w*(?:Error|Exception|Interrupt|Exit|Warning))\s*:\s*(?P<msg>.*)$'),
        re.compile(r'^(?P<type>(?:[\w.]+\.)?[A-Z]\w*(?:Error|Exception|Interrupt|Exit|Warning))\s*$'),
    ],
    "javascript": [
        re.compile(r'^(?P<type>[A-Z]\w*(?:Error|Exception))\s*:\s*(?P<msg>.*)$'),
    ],
    "typescript": [],
    "java": [
        re.compile(r'(?:Exception in thread "[^"]*"\s+)?(?P<type>[\w.$]+(?:Exception|Error|Throwable))(?:\s*:\s*(?P<msg>.*))?$'),
    ],
    "go": [
        re.compile(r'^panic:\s*(?P<msg>.*)$'),
    ],
    "rust": [
        re.compile(r'^error(?:\[(?P<code>E\d{4})\]):\s*(?P<msg>.*)$'),
    ],
    "c": [
        re.compile(r'^(?P<file>[^:]+):(?P<line>\d+):(?:\d+:)?\s*(?:fatal\s+)?error:\s*(?P<msg>.*)$'),
    ],
    "cpp": [
        re.compile(r'^(?P<file>[^:]+):(?P<line>\d+):(?:\d+:)?\s*(?:fatal\s+)?error:\s*(?P<msg>.*)$'),
        re.compile(r'^(?P<type>Segmentation fault|Aborted).*$'),
    ],
    "csharp": [
        re.compile(r'(?P<type>System\.\w+(?:Exception|Error))(?:\s*:\s*(?P<msg>.*))?$'),
        re.compile(r'^(?P<type>\w+(?:Exception|Error))\s*:\s*(?P<msg>.*)$'),
    ],
    "php": [
        re.compile(r'(?:Fatal error|Parse error|Warning|Notice):\s*(?P<msg>.*?)(?:\s+in\s+[^\s]+\.php.*)?$'),
    ],
    "ruby": [
        re.compile(r'^(?P<type>[A-Z]\w*(?:Error|Exception))\s*\((?P<msg>.*)\)\s*$'),
        re.compile(r'^(?P<type>[A-Z]\w*(?:Error|Exception))\s*(?::\s*(?P<msg>.*))?$'),
        re.compile(r'^(?P<msg>[^\n]*?)\s*\((?P<type>[A-Z]\w*(?:Error|Exception))\)\s*$'),
    ],
    "sql": [
        re.compile(r'ERROR:\s*(?P<msg>.*)$'),
        re.compile(r'SQLSTATE\[(?P<code>\w+)\][^:]*:\s*(?P<msg>.*)$'),
    ],
    "bash": [
        re.compile(r'^(?:bash|sh|zsh):\s*(?:line \d+:\s*)?(?P<type>command not found)\s*:?\s*(?P<msg>.*)$'),
        re.compile(r'^(?:bash|sh|zsh):\s*line \d+:\s*(?P<msg>.+?):\s*(?P<type>command not found)$'),
        re.compile(r'^(?:bash|sh|zsh):\s*(?P<msg>(?!line \d+).*?)(?::\s*(?P<type>command not found))?$'),
    ],
    "css": [
        re.compile(r'(?P<msg>.*Unknown property.*|.*Invalid property value.*|.*Expected .*)$', re.I),
    ],
}

_ERROR_LINE_PATTERNS["typescript"] = _ERROR_LINE_PATTERNS["javascript"]
_ERROR_LINE_PATTERNS["unknown"] = [
    re.compile(r'^(?P<type>[A-Z]\w*(?:Error|Exception))\s*:\s*(?P<msg>.*)$'),
    re.compile(r'^Error:\s*(?P<msg>.*)$'),
]


def parse_error(error_trace: str, language: str = "") -> Dict[str, Optional[Any]]:
    """Extract error_type, message, file, line, column from any error output."""
    text = (error_trace or "").strip()
    language = language or detect_language(text)
    file_path, line, col = _first_location(text, language)

    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip()]
    error_type = ""
    message = ""
    err_code = ""

    # Try patterns on lines from the end (the error is usually at the end),
    # but skip plain traceback frame lines.
    frame_like = re.compile(r'^\s*(at |from |File "|Traceback|Caused by:|\^+|~+$)')
    patterns = _ERROR_LINE_PATTERNS.get(language, _ERROR_LINE_PATTERNS["unknown"])
    for raw in reversed(lines):
        if frame_like.match(raw):
            continue
        stripped = raw.strip()
        for pat in patterns:
            m = pat.search(stripped)
            if m:
                gd = m.groupdict()
                error_type = gd.get("type") or ""
                message = gd.get("msg") or ""
                err_code = gd.get("code") or ""
                break
        if error_type or message:
            break

    # Go panic line has message only: split "runtime error: ..." into type + msg
    if language == "go" and message:
        if ":" in message:
            maybe_type, rest = message.split(":", 1)
            if "error" in maybe_type.lower() or "fault" in maybe_type.lower():
                error_type, message = maybe_type.strip(), rest.strip()
        if not error_type:
            error_type = "panic"
    if language == "rust" and message:
        error_type = err_code if err_code else (error_type or "CompileError")
    if language in ("c", "cpp"):
        error_type = "CompileError"
    if language == "bash" and not error_type:
        if "command not found" in text.lower():
            error_type = "CommandNotFound"
        else:
            error_type = "ShellError"
    if language == "css" and not error_type:
        error_type = "CssError"
    # bash writes its own name ("bash: line 3: ...") where other languages write a file path
    if language == "bash" and file_path in ("bash", "sh", "zsh"):
        file_path = ""

    if not error_type and message:
        # e.g. generic "Error: something"
        error_type = "Error"

    return {
        "language": language,
        "error_type": error_type or "UnknownError",
        "message": message.strip(),
        "file": file_path,
        "line": line,
        "column": col,
    }


# ---------------------------------------------------------------------------
# Rule knowledge base
# ---------------------------------------------------------------------------

def _r(why: str, fix: str, prevention: str = "") -> Dict[str, str]:
    return {"why": why.strip(), "fix": fix.strip(), "prevention": prevention.strip()}


# Keys are lowercase error names. `before` / `after` allow partial matching.
PYTHON_RULES: Dict[str, Dict[str, str]] = {
    "indexerror": _r(
        "You used an index that is outside the list/tuple/string length. Example: `items[5]` when `items` has only 3 items, or `items[-1]` on an empty list. In Python the last valid index is `len(items) - 1`.",
        "Check the length before indexing, or use a safe helper:\n```python\ndef get_item_safe(items, index, default=None):\n    if 0 <= index < len(items):\n        return items[index]\n    return default\n\nresult = get_item_safe(items, index)\n```\nIf you loop with `range()`, use `range(len(items))`, or better loop directly: `for item in items:`.",
        "Test with an empty list and with the boundary index. Prefer `items[-1]` only after `if items:`.",
    ),
    "keyerror": _r(
        "You read a dictionary key that does not exist: `data['phone']` when the dict only has `name` and `age`.",
        "Use `.get()` with a default, or check membership first:\n```python\nvalue = data.get('phone', 'N/A')\n# or\nif 'phone' in data:\n    value = data['phone']\n```\nFor requests/JSON input, validate required keys with a schema or an explicit check.",
        "Never trust external dicts. Use `.get()` at API boundaries and add a test with a missing key.",
    ),
    "typeerror": _r(
        "An operation got a value of the wrong type. Common causes: `None + 1`, calling a non-callable (`str` used as function), wrong number of function arguments, or mixing `str` and `int`.",
        "Check the value type before the operation, or convert explicitly:\n```python\nif a is None or b is None:\n    raise ValueError('a and b must not be None')\nresult = int(a) + int(b)\n```\nRead the full error message: it names the exact types and the operation that failed.",
        "Add type hints and run `mypy`/`pyright`. Convert user input once at the boundary (`int(raw)` inside try/except).",
    ),
    "valueerror": _r(
        "The type is right, but the value is not accepted. Common cases: `int('abc')`, `'12.5'` to `int`, unpacking the wrong number of values, or an invalid argument to a library call.",
        "Validate before converting and handle the failure:\n```python\ntry:\n    count = int(raw_value)\nexcept (ValueError, TypeError):\n    count = 0  # or raise a clear error\n```\nFor multiple return values check the length first: `a, b = pair` needs exactly 2 items.",
        "Validate input at the edge and never let raw user text reach `int()`/`float()` without error handling.",
    ),
    "attributeerror": _r(
        "You used `.something` on an object that does not have that attribute. Very common when the object is `None` (for example `user.name` where `user` is `None`), or when a module/variable has a different type than you expected.",
        "Guard against `None` and check the real type:\n```python\nif user is not None and hasattr(user, 'name'):\n    print(user.name)\n# or\nname = getattr(user, 'name', 'Unknown')\n```\nLook at the full error to see the object's type: `'NoneType' object has no attribute 'name'` means `user` was `None`.",
        "Return `None` only when callers handle it. Enable type checking and avoid `Any`.",
    ),
    "zerodivisionerror": _r(
        "You divided or took modulo by zero (`a / b` or `a % b` where `b == 0`). This includes integer division `a // b`.",
        "Check the divisor before dividing:\n```python\nif divisor == 0:\n    result = 0  # or raise ValueError('divisor must not be zero')\nelse:\n    result = value / divisor\n```",
        "Add a guard wherever the divisor comes from data or user input. Test with `0` explicitly.",
    ),
    "mathematical": _r("Numeric error.", "Check numeric inputs.", ""),
    "filenotfounderror": _r(
        "The path you passed does not exist (or is a directory, not a file). Relative paths depend on the current working directory, which is often different from the script folder.",
        "Build paths from the script location and check existence:\n```python\nfrom pathlib import Path\nbase = Path(__file__).resolve().parent\npath = base / 'data' / 'file.txt'\nif not path.is_file():\n    raise FileNotFoundError(f'Missing: {path}')\ntext = path.read_text()\n```",
        "Create files programmatically when missing, and log the resolved path in the error message.",
    ),
    "permissionerror": _r(
        "The OS blocked access to the file or folder. Causes: the file is read-only, the process runs as another user, the path is a protected system path, or the file is open in another program (Windows).",
        "Check permissions and use the right mode:\n```python\nimport os\nprint(os.access(path, os.W_OK))\npath.parent.mkdir(parents=True, exist_ok=True)\n```\nRun with the correct user, or change the file permissions from the shell (`chmod`).",
        "Write to a user data directory, not protected paths. Handle permission errors when the path comes from user input.",
    ),
    "modulenotfounderror": _r(
        "Python cannot import the module. Either the package is not installed in the current environment, or the module name/path is wrong, or you are running from a different folder than you think.",
        "Install the package in the same environment that runs the code and check the name:\n```bash\npython -m pip install <package>\n```\n```python\ntry:\n    import requests\nexcept ImportError:\n    requests = None\n```\nInside a project, make sure the package root is on `sys.path` or run with `python -m`.",
        "Pin dependencies in `requirements.txt`/`pyproject.toml` and use a virtual environment (`.venv`).",
    ),
    "importerror": _r(
        "The module exists, but an import inside it failed (often a missing dependency, a circular import, or a name that does not exist in that module).",
        "Read the line below the message; it usually names the missing symbol/module. Check for circular imports and wrong symbol names:\n```python\n# Instead of a top-level circular import, import inside the function\nfrom .other import helper\n```",
        "Keep imports acyclic, and check the package version if the symbol moved.",
    ),
    "nameerror": _r(
        "You used a variable/function name before defining it, or made a typo, or the name exists only inside another function scope.",
        "Define the name before use, or import it:\n```python\nfrom collections import Counter\n```\nCheck spelling and case (`user_id` vs `userId`), and pass variables as arguments instead of relying on global scope.",
        "Use an editor/linter (ruff, pylint) that reports undefined names.",
    ),
    "unboundlocalerror": _r(
        "A local variable is read before it is assigned. This usually happens when a variable is assigned inside an `if` branch that did not run, or when you assign to a global name inside a function (Python then treats it as local for the whole function).",
        "Initialize the variable before the condition, or declare `global`/`nonlocal` when you really mutate a shared variable:\n```python\ndef f(items):\n    result = None  # give it a default\n    if items:\n        result = items[0]\n    return result\n```",
        "Initialize every variable at the start of the function and avoid hidden global mutation.",
    ),
    "syntaxerror": _r(
        "Python cannot parse the file. Causes: missing colon after `if/for/def/class`, unclosed bracket/quote, missing comma, wrong indentation, or using keywords like `print 'x'` (Python 2 style).",
        "Read the caret (`^`) in the message; it points to the first bad token. Fix the line shown, then check the line above for an unclosed bracket or quote:\n```python\nif x > 0:\n    print(x)\n```",
        "Use a formatter and syntax checker on save. Run the file directly to get the exact error.",
    ),
    "indentationerror": _r(
        "The indentation does not match Python's rules: tabs mixed with spaces, a block body missing, or an extra indent that does not align with any block.",
        "Use 4 spaces consistently and align a block's body one level deeper than the header:\n```python\ndef f():\n    if True:\n        return 1\n    return 0\n```",
        "Configure your editor to insert 4 spaces for Tab and run a formatter (black/ruff format).",
    ),
    "taberror": _r(
        "One part of the file uses tab characters and another part uses spaces, so Python cannot know the indentation.",
        "Replace all tabs with 4 spaces (in VS Code: Convert Indentation to Spaces) and re-save.",
        "Set the editor to spaces only for Python files.",
    ),
    "recursionerror": _r(
        "A function keeps calling itself and never reaches the base case, so Python stops at its recursion limit (default 1000). Also common when a data structure has a cycle (e.g. JSON-like dict pointing to itself).",
        "Add or fix the base case, and make the recursive call move toward it:\n```python\ndef factorial(n):\n    if n <= 1:      # base case\n        return 1\n    return n * factorial(n - 1)\n```\nFor deep/cyclic structures use an iterative loop with a `seen` set.",
        "Write a unit test for the base case and for cycles in graph/tree code.",
    ),
    "memoryerror": _r(
        "Python ran out of memory. You created a huge list/string (`[x] * 10**9`), read a huge file at once, or the container/process has a low memory limit.",
        "Process data in chunks or use a generator instead of building big lists:\n```python\nwith open(path) as f:\n    for line in f:      # one line at a time\n        process(line)\n```\nDelete large objects when done (`del big_list`) and check the container limit.",
        "Stream data instead of loading it fully and add size limits on input.",
    ),
    "timeouterror": _r(
        "An operation did not finish in the allowed time. Network calls, database calls, or the sandbox run hit a deadline.",
        "Add an explicit timeout and handle the error, then retry with backoff where it makes sense:\n```python\nimport requests\ntry:\n    r = requests.get(url, timeout=5)\nexcept requests.Timeout:\n    r = None\n```",
        "Never call network/DB code without a timeout and make timeouts configurable.",
    ),
    "connectionerror": _r(
        "A network connection failed: wrong host/port, the server is down, no internet, or a firewall blocked it.",
        "Verify host and port, check the service is running, and handle the error:\n```python\nimport socket\ntry:\n    socket.create_connection((host, port), timeout=5)\nexcept OSError as e:\n    print('Cannot reach server:', e)\n```",
        "Use retries with backoff and a clear error message that includes the URL/host.",
    ),
    "connectionrefusederror": _r(
        "The host answered, but nothing is listening on that port (the server is not started, or it listens on another port/interface).",
        "Start the target service and check the port. For a local server, make sure it binds to the address you connect to (`127.0.0.1` vs `0.0.0.0`).",
        "Start dependency services before the app (docker compose/health checks).",
    ),
    "assertionerror": _r(
        "An `assert` statement was false, or a library check failed. Note: asserts can be disabled with `python -O`, so they should not be used for input validation.",
        "Print the actual values before the assert to see which side is wrong:\n```python\nresult = calculate(items)\nprint('result =', result)\nassert result == expected, f'got {result}, expected {expected}'\n```",
        "Assert only in tests and for internal invariants; validate user input with explicit `if ...: raise ValueError(...)`.",
    ),
    "keyboardinterrupt": _r(
        "The program received Ctrl+C (SIGINT). This is usually not a bug.",
        "Catch it only if you need cleanup:\n```python\ntry:\n    main()\nexcept KeyboardInterrupt:\n    print('Stopped by user')\n```",
        "Nothing to prevent; this is user-initiated.",
    ),
    "runtimeerror": _r(
        "A generic runtime failure raised by code you called. Causes depend on the message: event loop already running, dictionary changed size during iteration, thread started twice, no current event loop, etc. The message after the colon tells you which one.",
        "Read the message text, then apply the matching fix. Common case (event loop already running):\n```python\n# inside async code\nresult = await coro()\n# outside async code\nresult = asyncio.run(coro())\n```\nFor 'dictionary changed size during iteration', iterate over a copy: `for k in list(d.keys()):`.",
        "Search for the exact message text; each RuntimeError message has its own cause.",
    ),
    "notimplementederror": _r(
        "Code called a method or abstract method that was not implemented yet (for example an abstract method in a subclass, or a placeholder).",
        "Implement the method in the subclass, or do not call the base placeholder:\n```python\nclass Repo:\n    def save(self, item):\n        raise NotImplementedError('Subclasses must implement save')\n```",
        "Use `abc.ABC`/`@abstractmethod` so missing implementations fail at class creation time.",
    ),
    "overflowerror": _r(
        "A numeric result is too large for the target type, often `math.exp(1000)`, or converting a huge float to int in C extensions.",
        "Guard the input range or catch the error:\n```python\nimport math\ntry:\n    y = math.exp(x)\nexcept OverflowError:\n    y = float('inf')\n```",
        "Clamp inputs before math functions and use `decimal` for very large/exact numbers.",
    ),
    "unboundlocal": _r("Variable used before assignment.", "Initialize the variable before use.", ""),
    "connectionreset": _r(
        "The other side closed the connection suddenly (server crash, timeout, keep-alive mismatch).",
        "Retry the request once and log the URL. Check the server logs for what crashed.",
        "Add timeouts and retry logic.",
    ),
    "ssl": _r(
        "TLS/SSL verification failed: expired/self-signed certificate, wrong hostname, or missing CA bundle.",
        "Update CA certificates (`pip install --upgrade certifi`), fix the certificate, or point `verify=`/`ca_bundle` to the right CA for internal servers.",
        "Keep certificates valid and never disable verification in production.",
    ),
}

JS_RULES: Dict[str, Dict[str, str]] = {
    "typeerror": _r(
        "JavaScript tried to use a value as something it is not. The message tells you exactly which one: `Cannot read properties of undefined (reading 'name')` means the object before `.name` is `undefined`; `x is not a function` means `x` is not callable; `Cannot set property of null` means the object is `null`.",
        "Find the expression before the failing `.` and make sure it exists before using it:\n```javascript\nconst name = user?.name ?? 'Unknown';   // optional chaining + default\n// or\nif (!user) {\n  console.error('user is missing');\n  return;\n}\nconsole.log(user.name);\n```\nFor 'not a function', log the value and type: `console.log(typeof fn, fn)`. For JSON/API data, guard each level: `data && data.items && data.items.length`.",
        "Use TypeScript or JSDoc types, optional chaining, and default values. Validate API responses before use.",
    ),
    "referenceerror": _r(
        "You used a variable or function that is not declared in this scope (typo, missing `import`, `let`/`const` used before the line that declares it, or a Node.js module used in the browser).",
        "Declare or import the name before use, and check spelling/case:\n```javascript\n// Node.js\nconst fs = require('fs');\n// ES modules\nimport fs from 'node:fs';\n```\nIf it is a browser global, make sure the script containing it loads first. Remember `let`/`const` are not hoisted for use before their declaration (only `var` is, and `var` would be `undefined` instead).",
        "Enable strict mode (`'use strict'`) and use a linter (ESLint `no-undef`).",
    ),
    "syntaxerror": _r(
        "The JavaScript parser could not read the file. Common causes: missing bracket/quote/parenthesis, a stray comma, `await` outside an async function, or importing/exporting in a non-module context.",
        "Read the line number in the error (Node shows the file and line). Check the line above too for a missing closing `)`, `}` or `]`:\n```javascript\nasync function load() {      // if you use await, mark the function async\n  const res = await fetch(url);\n  return res.json();\n}\n```\nIn Node, add `\"type\": \"module\"` to package.json if you use `import`/`export`.",
        "Use a formatter/ESLint and run the file after each small change.",
    ),
    "rangeerror": _r(
        "A value is outside the allowed range: `new Array(-1)`, `toFixed(200)`, deep recursion (Maximum call stack size exceeded), or invalid array length.",
        "Validate the number before using it and replace recursion with a loop for deep data:\n```javascript\nif (!Number.isInteger(n) || n < 0) throw new RangeError('invalid length');\nconst arr = new Array(n);\n```",
        "Validate numeric input and avoid unbounded recursion.",
    ),
    "maximum call stack": _r(
        "Infinite or too-deep recursion. A function calls itself without reaching a base case, or a circular object is serialized with `JSON.stringify`.",
        "Fix the base case and make each call move toward it. For circular objects, skip cycles:\n```javascript\nfunction factorial(n) {\n  if (n <= 1) return 1;       // base case\n  return n * factorial(n - 1);\n}\n```",
        "Add a depth limit parameter and test the base case.",
    ),
    "cannot find module": _r(
        "Node.js could not resolve `require()`/`import`. The package is not installed, the path is wrong, or the extension/file is missing.",
        "Install the package in the same project and check the relative path:\n```bash\nnpm install <package>\n```\n```javascript\nimport x from './utils.js';   // ESM needs the extension and ./ for local files\n```",
        "Commit `package-lock.json`, run `npm install` after pulling, and use `node:fs` style for builtins.",
    ),
    "err_module_not_found": _r(
        "Node.js could not resolve a module (package not installed or wrong path).",
        "Run `npm install` in the project folder, and check local paths start with `./` and include the `.js` extension in ESM.",
        "Keep dependencies in package.json and lock the versions.",
    ),
    "eaddrinuse": _r(
        "The port is already used by another process (often an older copy of your own server still running).",
        "Stop the old process or use another port:\n```bash\nnpx kill-port 3000\n# or\nPORT=3001 node server.js\n```",
        "Make the port configurable via `process.env.PORT` and handle the error with a clear message.",
    ),
    "unhandledpromiserejection": _r(
        "An async operation failed and nothing caught the rejection, so Node treats it as an unhandled error.",
        "Always `await` your promises inside `try/catch`, or attach `.catch()`:\n```javascript\ntry {\n  const data = await fetchData();\n} catch (err) {\n  console.error('fetch failed', err);\n}\n```",
        "Do not leave floating promises. Add a global `process.on('unhandledRejection', ...)` handler for logging.",
    ),
    "null is not an object": _r(
        "You accessed a property on a `null` value (common in React Native/browser APIs such as `document.querySelector` returning `null`).",
        "Check for `null` before accessing, or narrow the type:\n```javascript\nconst el = document.querySelector('#app');\nif (!el) throw new Error('#app not found');\nel.textContent = 'ready';\n```",
        "Check DOM/API return values and enable strict null checks (TypeScript).",
    ),
    "undefined is not an object": _r(
        "You accessed a property on an `undefined` value. Usually the object was never assigned, a destructured key is missing, or an async value has not loaded yet.",
        "Guard the value before property access:\n```javascript\nconst items = response?.items ?? [];\nitems.forEach(item => console.log(item?.name));\n```",
        "Provide defaults for optional data and use optional chaining.",
    ),
}

JAVA_RULES: Dict[str, Dict[str, str]] = {
    "nullpointerexception": _r(
        "You called a method or read a field on an object that is `null`. The stack trace's first `at ...` line points to the exact expression.",
        "Find the object on that line that can be `null` and check it before use:\n```java\nif (user == null) {\n    throw new IllegalArgumentException(\"user must not be null\");\n}\nString name = user.getName();\n```\nOr use `Objects.requireNonNull(user, \"user\")`, and `Optional` for return values that may be absent.",
        "Annotate nullable values (`@Nullable`), enable null analysis in the IDE, and validate constructor arguments.",
    ),
    "arrayindexoutofboundsexception": _r(
        "You used an array/list index outside `0 .. length-1` (for example `arr[arr.length]` or an empty array `arr[0]`).",
        "Check the size first and use a for-each loop when you do not need the index:\n```java\nif (i >= 0 && i < arr.length) {\n    System.out.println(arr[i]);\n}\nfor (int value : arr) { System.out.println(value); }\n```",
        "Use enhanced for loops and test empty/boundary arrays.",
    ),
    "stringindexoutofboundsexception": _r(
        "You called `charAt(i)` or `substring(a, b)` with an index outside the string length. `substring` end index is exclusive and must be `<= length()`.",
        "Validate indexes before calling:\n```java\nif (i >= 0 && i < s.length()) {\n    char c = s.charAt(i);\n}\n```",
        "Use `isEmpty()`/`length()` checks and standard APIs like `startsWith`.",
    ),
    "numberformatexception": _r(
        "`Integer.parseInt()`/`Double.parseDouble()` received text that is not a valid number (empty string, spaces, letters, null).",
        "Wrap parsing in try/catch or check first:\n```java\ntry {\n    int n = Integer.parseInt(text.trim());\n} catch (NumberFormatException e) {\n    n = 0;\n}\n```",
        "Trim input and validate with a regex before parsing.",
    ),
    "classnotfoundexception": _r(
        "The JVM cannot find a class at runtime: the dependency jar is missing from the classpath, or the package name does not match the folder/import.",
        "Add the dependency to the build file (Maven/Gradle) and rebuild; check the package declaration matches the folder path.",
        "Keep dependencies in the build tool and avoid manual classpath edits.",
    ),
    "filenotfoundexception": _r(
        "Java could not find the file path you gave to `FileReader`/`Paths.get`. Relative paths are resolved from the working directory, not the source folder.",
        "Use an explicit path and check existence:\n```java\nPath p = Path.of(\"data\", \"file.txt\").toAbsolutePath();\nif (!Files.exists(p)) throw new FileNotFoundException(p.toString());\n```",
        "Pass paths as configuration and resolve them against a known base directory.",
    ),
    "sqlexception": _r(
        "The database rejected the statement: wrong table/column name, constraint violation, or connection issue. The message after the colon tells you which.",
        "Print the full SQL and message, then fix the identifier or data:\n```java\ntry (PreparedStatement ps = conn.prepareStatement(\"SELECT * FROM users WHERE id = ?\")) {\n    ps.setInt(1, userId);\n    ...\n}\n```\nUse `PreparedStatement` with `?` placeholders to avoid quoting bugs and SQL injection.",
        "Use migrations for schema changes and parameterized queries.",
    ),
    "unsupportedclassversionerror": _r(
        "You compiled with a newer Java version than the one running the program (or the reverse). The class file version does not match the JVM.",
        "Run with the same JDK you compiled with, or compile with `--release <version>`:\n```bash\njavac --release 17 Main.java\njava Main\n```",
        "Pin the JDK version in the project (pom.xml/gradle toolchain) and in CI.",
    ),
    "arithmeticexception": _r(
        "Usually integer division or modulo by zero (`10 / 0`). Unlike floating point, Java integer division by zero throws.",
        "Check the divisor before dividing:\n```java\nint result = divisor == 0 ? 0 : value / divisor;\n```",
        "Validate divisors that come from data and test with zero.",
    ),
    "illegalargumentexception": _r(
        "A method rejected its argument value (the message usually says what was wrong, e.g. 'port out of range').",
        "Check the argument against the method's documented range before calling; print the actual value in the error message.",
        "Validate inputs at API boundaries.",
    ),
    "concurrentmodificationexception": _r(
        "A collection was modified while being iterated (including removing from the same list inside a for-each loop).",
        "Use an explicit `Iterator` and `iterator.remove()`, or iterate a copy:\n```java\nIterator<String> it = list.iterator();\nwhile (it.hasNext()) {\n    String s = it.next();\n    if (s.isEmpty()) it.remove();\n}\n```\nOr use `list.removeIf(s -> s.isEmpty())`.",
        "Prefer `removeIf` and concurrent collections when multiple threads modify data.",
    ),
}

GO_RULES: Dict[str, Dict[str, str]] = {
    "index out of range": _r(
        "You indexed a slice/array/string with an index outside `0 .. len-1` (for example slicing after `len` or reading `arr[i]` of an empty slice).",
        "Check the length before indexing:\n```go\nif i >= 0 && i < len(items) {\n    v := items[i]\n    _ = v\n}\n```",
        "Guard user/index input and test with empty slices.",
    ),
    "nil map": _r(
        "You wrote to a `nil` map. A declared-but-not-initialized map (`var m map[string]int`) can be read, but writing to it panics.",
        "Initialize the map before writing:\n```go\nm := make(map[string]int)\nm[\"a\"] = 1\n// or for struct fields:\ntype S struct{ M map[string]int }\ns := S{M: make(map[string]int)}\n```",
        "Always initialize maps at creation and pass them by constructor.",
    ),
    "nil pointer dereference": _r(
        "You used a pointer that is `nil` (a struct pointer returned as nil, a missing optional field, or a nil interface).",
        "Check the pointer before using it:\n```go\nif user != nil {\n    fmt.Println(user.Name)\n}\n```\nFor functions that can fail, return `(value, error)` and check `err != nil` first.",
        "Return errors instead of nil pointers, and check pointer arguments.",
    ),
    "invalid memory address": _r(
        "A nil pointer was dereferenced (reading/writing a field or calling a method on `nil`).",
        "Check for `nil` before use and check errors from functions that return pointers: `u, err := findUser(id); if err != nil { ... }`.",
        "Prefer value types or explicit nil checks at boundaries.",
    ),
    "deadlock": _r(
        "All goroutines are waiting on each other, so Go aborts the program. Common causes: sending to an unbuffered channel with no receiver, waiting on a lock twice, or a wait group count mismatch.",
        "Make the channel buffered or start the receiver goroutine first:\n```go\nch := make(chan int, 1) // buffered, send does not block\nch <- 1\nfmt.Println(<-ch)\n```\nTake a full goroutine dump and look for the blocked channel/mutex operation.",
        "Keep channel direction explicit, close channels only from the sender, and avoid nested locks.",
    ),
    "all goroutines are asleep": _r(
        "The program deadlocked: every goroutine is blocked forever, so Go exits with this message.",
        "Look at the goroutine dump. Usually there is a channel send with no receiver, or `wg.Wait()` with a missing `wg.Done()`. Ensure every started goroutine calls `defer wg.Done()` and the channel has a reader.",
        "Use context timeouts and test concurrency with `go test -race`.",
    ),
    "type assertion": _r(
        "A type assertion failed (the stored value was not the expected type) or panicked with a nil interface.",
        "Use the two-value form so it does not panic:\n```go\nv, ok := x.(string)\nif !ok {\n    // handle the other type\n}\n```",
        "Prefer type switches and the comma-ok form.",
    ),
    "conversion": _r(
        "An explicit conversion is invalid (for example converting a float/string in a way Go does not allow, or a non-constant conversion).",
        "Check the types on both sides; use `strconv.Atoi` for string→int and `float64(x)` for numeric casts.\n```go\nn, err := strconv.Atoi(s)\nif err != nil { return err }\n```",
        "Let the compiler guide the types; avoid `unsafe` for conversions.",
    ),
    "missing return": _r(
        "A function with a return type reached its end without returning a value (often the compiler's message when a branch does not return).",
        "Ensure every code path returns (or panics):\n```go\nfunc sign(x int) string {\n    switch {\n    case x < 0:\n        return \"neg\"\n    case x > 0:\n        return \"pos\"\n    }\n    return \"zero\"\n}\n```",
        "Keep switch exhaustive and add a final return.",
    ),
}

RUST_RULES: Dict[str, Dict[str, str]] = {
    "e0382": _r(
        "Use of a moved value. Rust moved ownership of a value (for example into a function or a new variable) and you used the old variable afterwards.",
        "Pass by reference instead of moving, or clone when you need a copy:\n```rust\nfn print_name(name: &String) { println!(\"{}\", name); }\nlet name = String::from(\"A\");\nprint_name(&name);\nprintln!(\"still usable: {}\", name);\n```",
        "Borrow with `&` for read-only access and `&mut` for mutation instead of transferring ownership.",
    ),
    "e0502": _r(
        "Cannot borrow a value as mutable while it is also borrowed as immutable (or the reverse). This happens when you hold a reference and try to change the same value.",
        "Finish using the immutable reference before mutating, or restructure:\n```rust\nlet mut v = vec![1, 2, 3];\nv.push(4);                 // mutable borrow ends here\nlet first = &v[0];         // then immutable borrow\nprintln!(\"{}\", first);\n```",
        "Keep borrow scopes small with blocks `{ ... }`.",
    ),
    "e0308": _r(
        "Type mismatch: the value has a different type than expected (e.g. `i32` vs `usize`, `String` vs `&str`, or missing `Option`/`Result` handling).",
        "Convert explicitly or fix the annotation:\n```rust\nlet x: usize = 0;\nlet idx: usize = x + 1;\nlet s: &str = &my_string; // borrow String as &str\n```\nRead the 'expected ... found ...' part of the message to see both types.",
        "Let the compiler infer types and use `as`/`try_into()` only when the conversion is valid.",
    ),
    "e0425": _r(
        "Cannot find value/function in this scope: missing `use` import, typo, or the variable was defined in another scope/module.",
        "Add the `use` statement or fully qualify the path:\n```rust\nuse std::collections::HashMap;\nlet mut m = HashMap::new();\n```",
        "Let `cargo check` list the missing import suggestion; apply it.",
    ),
    "e0433": _r(
        "Failed to resolve a path/module (wrong crate name, missing `use`, or the module is not declared with `mod`).",
        "Check the module declaration and imports:\n```rust\nmod utils;\nuse utils::helper;\n```\nAnd add the crate to `Cargo.toml` if it is external.",
        "Keep module files declared and dependencies in Cargo.toml.",
    ),
    "e0599": _r(
        "No method named `x` found on this type. The trait that provides it is not in scope, or the type is different from expected.",
        "Add the trait import:\n```rust\nuse std::io::Write;\n```\nFor a custom trait, `use` it in the current module.",
        "Check the trait docs and import it where needed.",
    ),
    "e0658": _r(
        "You used an unstable or too-new Rust feature that is only available on nightly or a newer toolchain.",
        "Switch to stable equivalents, or update the toolchain:\n```bash\nrustup update stable\n```",
        "Pin the Rust version in `rust-toolchain.toml` and in CI.",
    ),
    "e0061": _r(
        "A function was called with the wrong number of arguments.",
        "Check the function signature (`cargo doc` or go-to-definition) and pass the right arguments. For generic calls, specify the type: `collect::<Vec<_>>()`.",
        "Use an IDE with rust-analyzer to see argument hints.",
    ),
    "unwrapped": _r(
        "`.unwrap()` or `.expect()` was called on an `Err`/`None`, so the program panicked. The panic message shows the value.",
        "Handle the error instead of unwrapping in real code:\n```rust\nmatch fs::read_to_string(\"config.toml\") {\n    Ok(text) => println!(\"{}\", text),\n    Err(e) => eprintln!(\"read failed: {}\", e),\n}\n```\nOr use `?` in a function that returns `Result`.",
        "Reserve `unwrap()` for tests and truly impossible cases.",
    ),
    "index out of bounds": _r(
        "A slice, Vec or array was indexed beyond its length (panic at runtime).",
        "Use `.get(i)` which returns `Option`, or check the length:\n```rust\nif let Some(v) = items.get(i) {\n    println!(\"{}\", v);\n}\n```",
        "Prefer iterators (`.iter()`, `.first()`, `.last()`) over indexing.",
    ),
}

CSHARP_RULES: Dict[str, Dict[str, str]] = {
    "nullreferenceexception": _r(
        "You accessed a member (`obj.Prop`, `obj.Method()`) on an object that is `null`. The first stack frame points to the exact line.",
        "Check for `null` before use, or use the null-conditional operator:\n```csharp\nvar name = user?.Name ?? \"Unknown\";\n```\nAnd enable nullable reference types in the project file:\n```xml\n<Nullable>enable</Nullable>\n```",
        "Annotate nullable variables and validate constructor/method arguments (`ArgumentNullException.ThrowIfNull(user)`).",
    ),
    "argumentnullexception": _r(
        "A method was called with `null` where it does not accept null (e.g. `int.Parse(null)` or a required parameter).",
        "Pass a valid value or handle the missing input before the call:\n```csharp\nif (string.IsNullOrWhiteSpace(input)) return;\nvar n = int.Parse(input);\n```",
        "Validate at API boundaries and use `TryParse` for numeric input.",
    ),
    "indexoutofrangeexception": _r(
        "An array/List index is outside `0 .. Count-1`, or the collection is empty.",
        "Check `Count`/`Length` first, or use `TryGetValue`/`ElementAtOrDefault`:\n```csharp\nif (list.Count > i) {\n    Console.WriteLine(list[i]);\n}\n```",
        "Use `foreach` where the index is not needed and test empty collections.",
    ),
    "formatException": _r(
        "`int.Parse`/`DateTime.Parse` got text in the wrong format (empty string, spaces, letters, wrong culture).",
        "Use `TryParse` instead of `Parse`:\n```csharp\nif (int.TryParse(text, out int n)) { /* use n */ }\n```",
        "Use culture-invariant parsing (`int.TryParse(text, NumberStyles.Integer, CultureInfo.InvariantCulture, out var n)`) for machine data.",
    ),
    "invalidoperationexception": _r(
        "An object/collection rejected an operation because it was in the wrong state (e.g. enumerating then modifying a list, reading a stream already closed, LINQ `.First()` on an empty sequence).",
        "Read the message. For empty sequences use `FirstOrDefault()`; for collections, materialize with `.ToList()` before changing during iteration.",
        "Check collection emptiness before `First()`/`Single()` and avoid modifying during enumeration.",
    ),
    "dividebyzeroexception": _r(
        "Integer division or modulo by zero.",
        "Check the divisor is not zero:\n```csharp\nif (divisor != 0) result = value / divisor;\n```",
        "Validate divisors coming from user data.",
    ),
    "keynotfoundexception": _r(
        "A dictionary key was not found (`dict[key]` or `dict.Add(existingKey)`).",
        "Use `TryGetValue` for reads and `ContainsKey` before `Add`:\n```csharp\nif (dict.TryGetValue(key, out var value)) {\n    // use value\n}\n```",
        "Use `TryAdd`/`TryGetValue` for dynamic data.",
    ),
    "sqlexception": _r(
        "The database rejected the command: invalid object name (wrong table/column), constraint violation, or login/connection failure.",
        "Inspect the inner exception message for the database's real reason, and use parameters instead of string concatenation:\n```csharp\nvar cmd = new SqlCommand(\"SELECT * FROM Users WHERE Id = @id\", conn);\ncmd.Parameters.AddWithValue(\"@id\", id);\n```",
        "Use migrations and parameterized commands.",
    ),
    "filenotfoundexception": _r(
        "A file path does not exist, or the relative path resolves to another folder than expected.",
        "Resolve the path from the app directory and check it:\n```csharp\nvar path = Path.Combine(AppContext.BaseDirectory, \"data\", \"file.txt\");\nif (!File.Exists(path)) throw new FileNotFoundException(path);\n```",
        "Pass absolute paths via configuration and verify deployment includes the data files.",
    ),
    "missingmember": _r(
        "The code references a method/property that the library does not have (wrong version or typo).",
        "Check the package version and the exact API name in the docs, then update or fix the call.",
        "Keep package versions aligned between projects.",
    ),
}

PHP_RULES: Dict[str, Dict[str, str]] = {
    "call to undefined function": _r(
        "You called a function that does not exist: typo, missing `require`/`include`, or an extension/module that is not enabled in php.ini.",
        "Load the file that defines it or install/enable the extension:\n```php\nrequire_once __DIR__ . '/helpers.php';\n$result = my_helper($x);\n```\nFor PHP 7, use `require` (PHP 8 throws Error instead of Fatal error).",
        "Use Composer autoloading and keep functions in classes.",
    ),
    "call to a member function": _r(
        "You called `->method()` on `null` or a non-object variable (for example `$user->getName()` where `$user` is null because the DB query found nothing).",
        "Check for null before the call:\n```php\nif ($user !== null) {\n    echo $user->getName();\n}\n// or PHP 8\n$name = $user?->getName() ?? 'Unknown';\n```",
        "Use strict types and return `?User` typing; check query results before using them.",
    ),
    "undefined variable": _r(
        "The variable was not defined on this code path (maybe the `if` branch that sets it did not run, or it is spelled differently).",
        "Initialize the variable before use or check with `isset`:\n```php\n$value = $value ?? 'default';\n```",
        "Keep `error_reporting(E_ALL)` on during development and enable strict typing (`declare(strict_types=1);`).",
    ),
    "undefined index": _r(
        "You read an array key that does not exist (`$_POST['email']` when the field was not sent, or `$row['name']` when the column is missing).",
        "Use the null-coalescing operator or `array_key_exists`:\n```php\n$email = $_POST['email'] ?? '';\nif (array_key_exists('name', $row)) {\n    echo $row['name'];\n}\n```",
        "Validate request input once at the top of the script and use defaults.",
    ),
    "parse error": _r(
        "A syntax error: missing semicolon, unbalanced bracket/quote, or a missing comma in an array.",
        "Fix the line reported (and check the line before it for an unclosed bracket or string):\n```php\n$items = ['a', 'b', 'c'];   // ending semicolon required\n```\nRun `php -l file.php` to check syntax.",
        "Use a formatter (`php-cs-fixer`) and check syntax before running.",
    ),
    "wrong number of arguments": _r(
        "A function/method was called with fewer or more arguments than declared (or the wrong closure signature).",
        "Check the function signature and pass all required arguments. In PHP 8 you can use named arguments to skip optional ones:\n```php\nmyFunc(name: 'Ali');\n```",
        "Use an IDE that shows parameter hints and typed signatures.",
    ),
    "divisionbyzeroerror": _r(
        "Division or modulo by zero in PHP 8 (PHP 7 returned 0 with a warning).",
        "Check the divisor before dividing:\n```php\n$result = $divisor != 0 ? $value / $divisor : 0;\n```",
        "Validate divisors from input.",
    ),
    "uncaught": _r(
        "An exception was thrown and no `try/catch` handled it, so the script stopped.",
        "Wrap the risky call in try/catch and handle or rethrow:\n```php\nuse PDOException;\ntry {\n    $pdo = new PDO($dsn, $user, $pass);\n} catch (PDOException $e) {\n    error_log($e->getMessage());\n    throw new RuntimeException('Database unavailable', 0, $e);\n}\n```\nRead the class name in the message to know which exception to catch.",
        "Add a global exception handler that logs and returns a clean error response.",
    ),
}

RUBY_RULES: Dict[str, Dict[str, str]] = {
    "nomethoderror": _r(
        "You called a method on an object that does not have it. The most common case is `nil` (e.g. `user.name` where `user` is `nil`). The message says 'for nil' when that is the case.",
        "Guard against nil or use the safe navigation operator:\n```ruby\nname = user&.name || 'Unknown'\n```\nIf it is a missing method on a real object, check the spelling and the object's class (`p user.class`).",
        "Use `&.` on nullable values and add tests for missing records.",
    ),
    "nameerror": _r(
        "A local variable or constant was not defined in this scope (typo, or defined inside a block/another method).",
        "Define it before use, or pass it as a method argument:\n```ruby\ndef greet(name)\n  puts \"Hi #{name}\"\nend\n```",
        "Use `rubocop` to catch undefined names and keep method scope small.",
    ),
    "argumenterror": _r(
        "A method got the wrong number of arguments (Ruby methods are strict about argument count).",
        "Check the method definition and pass matching arguments, or give defaults:\n```ruby\ndef greet(name = 'Guest')\n  \"Hi #{name}\"\nend\n```",
        "Use default parameters and keyword arguments for optional options.",
    ),
    "typeerror": _r(
        "A value was not the expected type (e.g. `nil` where a collection is required, or concatenating a number to a string).",
        "Convert or check before use:\n```ruby\nraise 'items must be an Array' unless items.is_a?(Array)\ntotal = items.sum\n```",
        "Use type checks at boundaries and avoid implicit `to_s` on unknown values.",
    ),
    "loaderror": _r(
        "Ruby could not load a file or gem: the gem is not installed, the `require` path is wrong, or the file is not in the load path.",
        "Install the gem and check the require name (gems can have a different require name than the gem name):\n```bash\nbundle install\n```\n```ruby\nrequire 'json'\n```",
        "Use Bundler with a Gemfile.lock.",
    ),
    "zerodivisionerror": _r(
        "Division by zero (integer division).",
        "Check the divisor before dividing:\n```ruby\nresult = divisor.zero? ? 0 : value / divisor\n```",
        "Validate divisors from input.",
    ),
    "nomethod": _r("Unknown method call.", "Check object class and spelling.", ""),
}

SQL_RULES: Dict[str, Dict[str, str]] = {
    "does not exist": _r(
        "The table, column, or relation name in the query is wrong, or you are connected to the wrong database/schema, or the migration was not applied.",
        "Check the real schema and qualify the table:\n```sql\nSELECT column_name FROM information_schema.columns WHERE table_name = 'users';\n```\nThen fix the name (quoted identifiers are case-sensitive in PostgreSQL after `CREATE TABLE \"Users\"`).",
        "Run migrations in every environment and never create tables manually only in production.",
    ),
    "syntax error": _r(
        "The SQL text cannot be parsed: missing comma/parenthesis, a typo (`FORM` instead of `FROM`), a reserved word used as a column name, or a trailing comma in `SELECT`.",
        "Fix the token near the position in the error message; quote reserved identifiers and test the query piece by piece:\n```sql\nSELECT id, name FROM users WHERE active = true;\n```",
        "Develop queries with a formatter/IDE and keep them in migration files.",
    ),
    "unique constraint": _r(
        "The insert/update would create a duplicate value for a column that must be unique (e.g. email).",
        "Use an upsert or check first:\n```sql\nINSERT INTO users (email, name) VALUES ($1, $2)\nON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name;\n```",
        "Validate duplicate input at the application layer and use DB constraints as the final guard.",
    ),
    "not-null": _r(
        "You tried to insert/update NULL into a column that is NOT NULL, and no default exists.",
        "Provide a value in the insert or add a default in the migration:\n```sql\nALTER TABLE users ALTER COLUMN name SET DEFAULT '';\n```",
        "Validate required fields before writing and define sensible defaults.",
    ),
    "foreign key": _r(
        "The value references a parent row that does not exist, or you tried to delete a parent row that children still reference.",
        "Insert the parent first / use the correct id, or delete children first (or `ON DELETE CASCADE`):\n```sql\nINSERT INTO orders (user_id, total) VALUES (42, 100.00);\n```",
        "Check referenced ids exist and choose the delete behavior on purpose.",
    ),
    "deadlock": _r(
        "Two transactions wait on locks the other holds. One was chosen as the victim and rolled back.",
        "Keep transactions short, access tables in the same order everywhere, and retry the rolled-back transaction once.",
        "Avoid doing network/LLM calls inside a transaction and add retries for transient deadlocks.",
    ),
    "too many connections": _r(
        "The database connection limit is reached: connections are not closed, or the pool size is too high for the plan.",
        "Close connections (use a context manager/pool), lower the pool size, or increase the server limit. In Python:\n```python\nwith pool.connection() as conn:\n    ...  # returned to the pool here\n```",
        "Use a connection pool with a bound size and monitor active connections.",
    ),
    "permission denied": _r(
        "The DB user has no privilege for that table/schema/database (or a file-level permission issue in MySQL).",
        "Grant the required privilege or connect with the right user:\n```sql\nGRANT SELECT, INSERT ON TABLE users TO app_user;\n```",
        "Use least-privilege roles created by migrations.",
    ),
    "timeout": _r(
        "The query/connection took longer than the timeout. Common causes: missing index on a filter column, a huge table scan, lock waits, or network latency.",
        "Add an index for the columns in `WHERE`/`JOIN`, and limit the result:\n```sql\nCREATE INDEX idx_orders_user_id ON orders (user_id);\nSELECT id, total FROM orders WHERE user_id = 42 ORDER BY created_at DESC LIMIT 20;\n```",
        "Use `EXPLAIN ANALYZE` on slow queries and set a statement timeout.",
    ),
}

BASH_RULES: Dict[str, Dict[str, str]] = {
    "commandnotfound": _r(
        "The shell cannot find the command you typed: it is not installed, not on `PATH`, or is a typo.",
        "Install it or use the full path, and check PATH:\n```bash\nwhich python3 || sudo apt-get install -y python3\n```",
        "Pin required tools in setup scripts and check them at the start of the script.",
    ),
    "no such file or directory": _r(
        "A script/file path does not exist, or the shebang line points to a missing interpreter (e.g. `#!/bin/bash` missing on Alpine).",
        "Check the path and permissions before running, and fix the shebang:\n```bash\nif [ ! -f \"$file\" ]; then echo \"missing: $file\" >&2; exit 1; fi\n```",
        "Use `set -euo pipefail` and validate paths at the start of the script.",
    ),
    "permission denied": _r(
        "The file is not executable, or the script lacks read permission, or it is mounted `noexec`.",
        "Make it executable and run it normally:\n```bash\nchmod +x script.sh\n./script.sh\n```",
        "Commit executable bits in git (`git update-index --chmod=+x script.sh`).",
    ),
    "bad substitution": _r(
        "The shell tried to expand `${...}` with invalid syntax (wrong shell, e.g. bash-only `${var,,}` used under `sh`/dash, or a typo in braces).",
        "Use bash for bash syntax (`#!/usr/bin/env bash`) or rewrite with POSIX forms:\n```bash\nname=\"${name:-default}\"\n```",
        "Always declare the interpreter in the shebang and test with `shellcheck`.",
    ),
    "unbound variable": _r(
        "`set -u` is on and you used a variable that was never set (empty/unset `$1`, missing env var).",
        "Give defaults or check before use:\n```bash\nname=\"${1:-default}\"\n: \"${API_KEY:?API_KEY is required}\"\n```",
        "Use `${var:-default}` and validate required env vars at script start.",
    ),
    "syntax error near unexpected token": _r(
        "The shell failed to parse the script: an `if`/`for` without `then`/`do`, an unmatched quote, or Windows CRLF line endings.",
        "Check the line reported and the one before it, and convert CRLF to LF:\n```bash\nsed -i 's/\\r$//' script.sh\nbash -n script.sh   # syntax check only\n```",
        "Add `.gitattributes` with `*.sh text eol=lf` and run `shellcheck`.",
    ),
    "exit code 126": _r(
        "The command was found but cannot be executed: missing execute permission or wrong architecture/interpreter.",
        "Check permissions and shebang: `ls -l script.sh` then `chmod +x script.sh`.",
        "Set executable bits and use the correct interpreter path.",
    ),
    "exit code 137": _r(
        "The process was killed with SIGKILL (128+9) — usually the container/OS ran out of memory (OOM).",
        "Reduce memory use or raise the container limit. Check `dmesg | grep -i oom` or the container's exit reason.",
        "Set memory limits in deployment config and monitor usage.",
    ),
}

CSS_RULES: Dict[str, Dict[str, str]] = {
    "unknown property": _r(
        "The CSS property name is wrong or is not supported by the target browser (typo like `widht`, vendor prefix needed, or a preprocessor variable not resolved).",
        "Check the spelling against MDN and add the needed prefix if required:\n```css\n.box {\n  width: 100%;\n  -webkit-user-select: none;\n  user-select: none;\n}\n```",
        "Run a CSS linter (stylelint) and set the browser targets with autoprefixer.",
    ),
    "invalid property value": _r(
        "The value does not fit the property's syntax (e.g. `color: #12345` with 5 hex digits, `width: 100` without a unit, `display: flexbox`).",
        "Use a valid value with a unit where needed:\n```css\n.box { width: 100px; color: #112233; display: flex; }\n```",
        "Use a CSS validator/linter and design tokens.",
    ),
}

CCPP_RULES: Dict[str, Dict[str, str]] = {
    "not declared in this scope": _r(
        "The compiler reached this line and has not seen a declaration for that name yet: missing `#include`, a typo in the name, or the identifier is defined later in the file.",
        "Add the needed header (`#include <vector>` etc.) or move the declaration/function before its first use. Check spelling and namespaces (`std::string` vs `string`):\n```cpp\n#include <iostream>\nint main() { std::cout << \"hi\"; return 0; }\n```",
        "Enable compiler warnings (`-Wall -Wextra`) and compile often.",
    ),
    "was not declared": _r(
        "The name is unknown at this point: missing `#include`, wrong scope/namespace, or a typo.",
        "Include the header or qualify the name (`std::vector`, `my_ns::helper`). Check that the declaration appears before the use.",
        "Compile with `-Wall -Wextra` and include what you use.",
    ),
    "no such file or directory": _r(
        "The compiler/process cannot open a file: wrong include path, missing header/library, or a runtime file path that does not exist.",
        "Install the missing package/header or pass the correct include path (`-I path/to/headers`), and check runtime file paths.\n```bash\ng++ main.cpp -I./include -o app\n```",
        "Document required packages and add include dirs to the build file.",
    ),
    "undefined reference": _r(
        "The code compiled but the linker could not find the definition of a function/variable. You declared it (or included the header) but did not link the library or compile the .cpp/.c file that defines it.",
        "Add the source file or the library to the build command:\n```bash\ng++ main.cpp helper.cpp -o app\n# or\ng++ main.cpp -lm -o app\n```",
        "Keep a build file (Makefile/CMake) listing all sources and libraries.",
    ),
    "expected": _r(
        "Syntax error: the compiler expected a token (usually `;`, `)`, or `}`) and found something else. The most common cause is a missing semicolon on the previous line or an unclosed bracket.",
        "Look at the reported line and the line above it. Add the missing `;`, close the bracket, and check braces match:\n```cpp\nint main() {\n    int x = 1;\n    return x;\n}\n```",
        "Run a formatter and compile after small edits.",
    ),
    "segmentation fault": _r(
        "The program accessed memory it does not own: dereferencing a null/dangling pointer, array out-of-bounds access, use after free, or unbounded recursion (stack overflow).",
        "Rebuild with debug symbols and sanitizers to find the exact line:\n```bash\ng++ -g -fsanitize=address,undefined main.cpp -o app\n./app\n```\nCheck every pointer before dereferencing and every array index against its size.",
        "Use `std::vector`/smart pointers instead of raw arrays, enable ASan in tests, and initialize pointers to `nullptr`.",
    ),
    "no matching function": _r(
        "A function was called with argument types or count that do not match any overload.",
        "Check the function signature and pass the exact types (cast or convert explicitly if needed).",
        "Enable `-Wall` and read the 'candidate' lines in the error to see expected types.",
    ),
    "redefinition": _r(
        "A variable/function/class with this name was already defined in the same scope (or a header included twice without include guards).",
        "Rename one of them or remove the duplicate. For headers add `#pragma once` or include guards.",
        "Add `#pragma once` to headers and declare functions in headers, define them once in one .cpp.",
    ),
    "no member named": _r(
        "You accessed a struct/class member that does not exist (typo or missing header).",
        "Check the struct definition and member spelling; make sure the header is included.",
        "Use an IDE with clangd for member completion and errors.",
    ),
}

GENERIC_RULES: Dict[str, Dict[str, str]] = {
    "connection refused": _r(
        "The target host answered but no service is listening on that port, or a firewall rejects it.",
        "Verify the service is running and the host/port are correct. Start it, or change the configured URL/port.",
        "Add health checks and retries for service startup order.",
    ),
    "permission denied": _r(
        "The operating system or remote server denied access to the resource (file permissions, missing role, or blocked key/authentication).",
        "Check the identity the process runs as and the permissions on the resource. Fix the permission or authenticate with the right credentials.",
        "Use least-privilege accounts and document required permissions.",
    ),
    "out of memory": _r(
        "The process could not allocate more memory (RAM or container limit reached).",
        "Reduce batch/chunk size, stream data instead of loading it, or increase the memory limit.",
        "Monitor memory usage and set explicit limits.",
    ),
    "timed out": _r(
        "An operation did not finish within the deadline.",
        "Increase the timeout only after checking why it is slow (slow query, unreachable host, big payload). Add retries with backoff.",
        "Set timeouts on every network/database call and monitor latency.",
    ),
    "not found": _r(
        "A required resource (file, URL, route, package) does not exist at the given path/name.",
        "Print the exact resolved path/URL in the error and verify it exists. Fix the typo, add the file, or correct the base URL.",
        "Centralize paths/config and validate them at startup.",
    ),
    "no such file": _r(
        "A required file or directory does not exist at the given path.",
        "Print the resolved absolute path, then create the file/directory or fix the path. For script-generated files, make sure the parent directory exists first.",
        "Validate paths at startup and create parent directories explicitly.",
    ),
    "invalid syntax": _r(
        "The parser could not read the code/text because of a typo or missing character.",
        "Fix the token at the reported line/column (and check the line before for an unclosed bracket/quote). Run the language's syntax checker.",
        "Use a formatter and syntax checker before running.",
    ),
    "unexpected": _r(
        "The parser found a token it did not expect at this position (missing comma, closing bracket, or keyword).",
        "Look at the reported line and the previous line for an unclosed bracket/paren/quote or a missing comma, then fix it.",
        "Use a formatter/linter to catch syntax issues early.",
    ),
}


LANGUAGE_RULES: Dict[str, Dict[str, Dict[str, str]]] = {
    "python": PYTHON_RULES,
    "javascript": JS_RULES,
    "typescript": JS_RULES,
    "java": JAVA_RULES,
    "go": GO_RULES,
    "rust": RUST_RULES,
    "csharp": CSHARP_RULES,
    "php": PHP_RULES,
    "ruby": RUBY_RULES,
    "sql": SQL_RULES,
    "bash": BASH_RULES,
    "css": CSS_RULES,
    "c": CCPP_RULES,
    "cpp": CCPP_RULES,
}


def _rule_key_matches(key: str, candidate: str) -> bool:
    """Match a rule key against an error type or message fragment."""
    k = key.lower()
    c = candidate.lower()
    if not k or not c:
        return False
    if k == c:
        return True
    # normalized compare: ignore dots, spaces, underscores
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s)
    if norm(k) == norm(c):
        return True
    return k in c or c in k


def _find_rule(language: str, error_type: str, message: str) -> Optional[Dict[str, str]]:
    """Find the best rule for the language/error, falling back to message keywords."""
    candidates = [error_type or "", message or ""]
    # Also try the message's leading fragment (Go panic text etc.)
    if ":" in (message or ""):
        candidates.append(message.split(":", 1)[0])

    rules = LANGUAGE_RULES.get(language, {})
    # 1) exact-ish match on error type first
    for cand in candidates:
        for key, rule in rules.items():
            if _rule_key_matches(key, cand):
                return rule
    # 2) match on any fragment of the message (keyword rules)
    joined = f"{error_type} {message}".lower()
    for key, rule in rules.items():
        key_norm = key.lower()
        if len(key_norm) > 4 and key_norm in joined:
            return rule
    # 3) generic multi-language rules
    for cand in candidates:
        for key, rule in GENERIC_RULES.items():
            if _rule_key_matches(key, cand):
                return rule
    for key, rule in GENERIC_RULES.items():
        if key in joined:
            return rule
    return None


def _generic_explanation(language: str, error_type: str, message: str) -> Dict[str, str]:
    """Always-useful fallback when no rule matches."""
    lang_name = language if language != "unknown" else "this language"
    why = (
        f"The program stopped with `{error_type}`"
        + (f": {message}" if message else ".")
        + f" No specific rule is stored for this error in {lang_name}, but the message text and the failing line tell you the cause. "
          "Read the failing line and the values it uses at that moment."
    )
    fix = (
        "1. Go to the file and line shown in the location above.\n"
        "2. Print the values used on that line just before it runs (log/print/console.log).\n"
        "3. Check the three usual causes: value is `null`/`None`/`undefined`, collection is empty or index is out of range, value has the wrong type.\n"
        "4. Fix the value at its source (validate input or check the previous function's return) instead of hiding the error.\n"
        "5. Add a test that reproduces the failing line, then re-run it."
    )
    prevention = (
        "Validate external input at the boundary, check return values for null/errors, and add a regression test for this exact case."
    )
    return {"why": why, "fix": fix, "prevention": prevention}


# ---------------------------------------------------------------------------
# Code context
# ---------------------------------------------------------------------------

def _read_code_snippet(file_path: str, line: Optional[int], context: int = 2) -> str:
    if not file_path or line is None:
        return ""
    try:
        if not os.path.isfile(file_path):
            return ""
        with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        start = max(0, line - 1 - context)
        end = min(len(lines), line + context)
        out = []
        for idx in range(start, end):
            marker = ">" if idx + 1 == line else " "
            out.append(f"{marker} {idx + 1:4d} | {lines[idx].rstrip()}")
        return "\n".join(out)
    except OSError:
        return ""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def explain_error(
    error_trace: str,
    failing_file: str = "",
    failing_line: Optional[int] = None,
    language: Optional[str] = None,
    code_context: str = "",
) -> ErrorExplanation:
    """
    Explain any error in any supported language: what it is, why it happened,
    and how to fix it. Never raises for unknown input.
    """
    text = error_trace or ""
    lang = detect_language(text, failing_file, language)
    parsed = parse_error(text, lang)

    file_path = parsed["file"] or failing_file or ""
    line = parsed["line"] if parsed["line"] is not None else failing_line
    col = parsed["column"]
    error_type = parsed["error_type"]
    message = parsed["message"]

    if lang == "unknown" and file_path:
        # last chance: file extension given but trace had no language hints
        ext_lang = EXT_LANGUAGE.get(os.path.splitext(file_path)[1].lower())
        if ext_lang:
            lang = ext_lang
            parsed = parse_error(text, lang)
            error_type = parsed["error_type"]

    rule = _find_rule(lang, error_type, message)
    matched = rule is not None
    if rule is None:
        rule = _generic_explanation(lang, error_type, message)

    snippet = code_context or _read_code_snippet(file_path, line)

    return ErrorExplanation(
        language=lang,
        error_type=error_type,
        message=message,
        file=file_path,
        line=line,
        column=col,
        code_snippet=snippet.rstrip(),
        why=rule["why"],
        fix=rule["fix"],
        prevention=rule["prevention"],
        confidence="high" if matched else "low",
        matched_rule=matched,
        raw_trace=text,
    )


def explain_error_markdown(
    error_trace: str,
    failing_file: str = "",
    failing_line: Optional[int] = None,
    language: Optional[str] = None,
    code_context: str = "",
) -> str:
    """Convenience wrapper that returns the Markdown explanation."""
    return explain_error(
        error_trace, failing_file, failing_line, language, code_context
    ).to_markdown()


def supported_languages() -> List[str]:
    return sorted(LANGUAGE_RULES.keys())
