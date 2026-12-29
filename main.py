"""
FastAPI backend untuk Pascal-like Interpreter (Python PLY)
Menghubungkan Interpreter.py dengan antarmuka web index.html
"""

import contextlib
import io
import math
import threading
import time
from pathlib import Path
from pprint import pformat
from typing import Any, Dict, List, Optional, Tuple

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import Interpreter

BASE_DIR = Path(__file__).resolve().parent
INDEX_HTML_PATH = BASE_DIR / "index.html"

app = FastAPI(
    title="Pascal-like Interpreter API",
    description="API untuk Lexical Analyzer, Syntax Analyzer (Parser), dan Interpreter Pascal-like berbasis Python PLY.",
    version="1.0.0",
)

STATIC_DIR = BASE_DIR / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Guard untuk state global di dalam Interpreter.py (lexer, lexical_errors, syntax_errors)
_exec_lock = threading.Lock()

KEYWORD_TYPES = {
    "PROGRAM", "VAR", "INTEGER", "REAL", "BEGIN", "FOR", "TO", "DOWNTO",
    "DO", "IF", "THEN", "ELSE", "WHILE", "WRITE", "WRITELN", "END",
    "MOD", "DIV", "AND", "OR", "NOT",
}
OPERATOR_TYPES = {
    "ASSIGN", "NE", "LE", "GE", "EQ", "LT", "GT",
    "PLUS", "MINUS", "MULTIPLY", "DIVIDE",
}
LITERAL_TYPES = {"NUMBER", "STRING"}
DELIMITER_TYPES = {"COMMA", "COLON", "SEMICOLON", "LPAREN", "RPAREN", "DOT"}


class RunRequest(BaseModel):
    code: str
    pascal_real_format: bool = True
    max_steps: int = Field(default=100_000, ge=1, le=1_000_000)


def _json_safe(value: Any) -> Any:
    """Konversi rekursif agar AST/variabel aman diserialisasi JSON (termasuk inf/nan)."""
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return str(value)
        return value
    if isinstance(value, tuple):
        return [_json_safe(item) for item in value]
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    return value


def _extract_program_meta(ast: Any) -> Tuple[Optional[str], Dict[str, str]]:
    """Ambil nama program dan peta tipe variabel deklarasi dari AST root."""
    if not (isinstance(ast, tuple) and len(ast) >= 3 and ast[0] == "PROGRAM"):
        return None, {}

    program_name = ast[1]
    var_types: Dict[str, str] = {}
    for decl in ast[2]:
        if isinstance(decl, tuple) and len(decl) == 3 and decl[0] == "VAR_DECL":
            _, id_list, var_type = decl
            norm_type = str(var_type).upper()
            for name in id_list:
                var_types[str(name).upper()] = norm_type
    return program_name, var_types


def _infer_type(value: Any) -> str:
    if value is None:
        return "UNKNOWN"
    if isinstance(value, bool):
        return "BOOLEAN"
    if isinstance(value, int):
        return "INTEGER"
    if isinstance(value, float):
        return "REAL"
    if isinstance(value, str):
        return "STRING"
    return type(value).__name__.upper()


def _format_var_value(value: Any, pascal_real_format: bool) -> str:
    if value is None:
        return "Unassigned"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, float):
        if pascal_real_format and math.isfinite(value):
            mantissa, exp = f"{value:.16E}".split("E")
            sign = exp[0]
            exp_digits = exp[1:].zfill(3)
            return f"{mantissa}E{sign}{exp_digits}"
        return str(value)
    return str(value)


def _token_category(token_type: str) -> str:
    if token_type in KEYWORD_TYPES:
        return "keyword"
    if token_type == "ID":
        return "identifier"
    if token_type in LITERAL_TYPES:
        return "literal"
    if token_type in OPERATOR_TYPES:
        return "operator"
    if token_type in DELIMITER_TYPES:
        return "delimiter"
    return "other"


def execute_source(
    code: str,
    pascal_real_format: bool = True,
    max_steps: int = 100_000,
) -> Dict[str, Any]:
    """Jalankan tokenisasi, parsing, dan interpretasi secara thread-safe."""
    start = time.perf_counter()

    with _exec_lock:
        silent_buf = io.StringIO()
        with contextlib.redirect_stdout(silent_buf):
            try:
                result = Interpreter.run_pascal(
                    code,
                    stream_to_stdout=False,
                    pascal_real_format=pascal_real_format,
                    max_steps=max_steps,
                )
            except Exception as exc:
                result = {
                    "success": False,
                    "ast": None,
                    "output": "",
                    "variables": {},
                    "lexical_errors": list(Interpreter.lexical_errors),
                    "syntax_errors": list(Interpreter.syntax_errors),
                    "runtime_errors": [f"Runtime error: {exc}"],
                }

            tokens, _ = Interpreter.tokenize(code)

    elapsed_ms = (time.perf_counter() - start) * 1000.0

    raw_ast = result.get("ast")
    program_name, var_types = _extract_program_meta(raw_ast)
    ast_text = pformat(raw_ast, width=72, sort_dicts=False) if raw_ast is not None else ""

    tokens_payload: List[Dict[str, Any]] = [
        {
            "index": idx + 1,
            "type": tok.type,
            "value": str(tok.value),
            "line": tok.lineno,
            "category": _token_category(tok.type),
        }
        for idx, tok in enumerate(tokens)
    ]

    raw_vars = result.get("variables", {})
    variables_detail = [
        {
            "name": name,
            "type": var_types.get(name, _infer_type(val)),
            "value": _json_safe(val),
            "formatted": _format_var_value(val, pascal_real_format),
            "assigned": val is not None,
        }
        for name, val in raw_vars.items()
    ]

    return {
        "success": bool(result.get("success", False)),
        "program_name": program_name,
        "output": result.get("output", ""),
        "ast": _json_safe(raw_ast),
        "ast_text": ast_text,
        "tokens": tokens_payload,
        "variables": _json_safe(raw_vars),
        "variables_detail": variables_detail,
        "lexical_errors": list(result.get("lexical_errors", [])),
        "syntax_errors": list(result.get("syntax_errors", [])),
        "runtime_errors": list(result.get("runtime_errors", [])),
        "elapsed_ms": round(elapsed_ms, 2),
    }


@app.get("/", response_class=HTMLResponse)
def index():
    if not INDEX_HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="index.html tidak ditemukan.")
    return HTMLResponse(content=INDEX_HTML_PATH.read_text(encoding="utf-8"))


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/run")
def run_code(req: RunRequest):
    return execute_source(
        code=req.code,
        pascal_real_format=req.pascal_real_format,
        max_steps=req.max_steps,
    )
