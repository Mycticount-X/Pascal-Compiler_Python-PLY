"""
Python Interpreter
Compilation Technique
Language: Pascal-like
"""


"""
LEXICAL ANALYZER
"""

import math
import sys
from pprint import pprint
import ply.lex as lex
import ply.yacc as yacc

reserved = {
    "PROGRAM": "PROGRAM",
    "VAR": "VAR",
    "INTEGER": "INTEGER",
    "REAL": "REAL",
    "BEGIN": "BEGIN",
    "FOR": "FOR",
    "TO": "TO",
    "DO": "DO",
    "IF": "IF",
    "MOD": "MOD",
    "THEN": "THEN",
    "ELSE": "ELSE",
    "WRITE": "WRITE",
    "WRITELN": "WRITELN",
    "END": "END",
    "DOWNTO": "DOWNTO",
    "WHILE": "WHILE",
    "DIV": "DIV",
    "AND": "AND",
    "OR": "OR",
    "NOT": "NOT",
}

tokens = (
    "PROGRAM",
    "VAR",
    "INTEGER",
    "REAL",
    "BEGIN",
    "FOR",
    "TO",
    "DO",
    "IF",
    "MOD",
    "THEN",
    "ELSE",
    "WRITE",
    "WRITELN",
    "END",
    "ID",
    "NUMBER",
    "STRING",
    "ASSIGN",
    "NE",
    "LE",
    "GE",
    "EQ",
    "LT",
    "GT",
    "PLUS",
    "MINUS",
    "MULTIPLY",
    "DIVIDE",
    "COMMA",
    "COLON",
    "SEMICOLON",
    "LPAREN",
    "RPAREN",
    "DOT",
    "DOWNTO",
    "WHILE",
    "DIV",
    "AND",
    "OR",
    "NOT",
)

t_ASSIGN = r":="
t_NE = r"<>"
t_LE = r"<="
t_GE = r">="

# Relational operators (single-character)
t_EQ = r"="
t_LT = r"<"
t_GT = r">"

# Arithmetic operators
t_PLUS = r"\+"
t_MINUS = r"-"
t_MULTIPLY = r"\*"
t_DIVIDE = r"/"

# Delimiters
t_COMMA = r","
t_COLON = r":"
t_SEMICOLON = r";"
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_DOT = r"\."

# Error Storer
lexical_errors = []


def t_NUMBER(t):
    r"\d+(\.\d+)?([eE][+-]?\d+)?"
    t.value = (
        float(t.value)
        if ("." in t.value or "e" in t.value or "E" in t.value)
        else int(t.value)
    )
    return t


def t_STRING(t):
    r"'([^'\n]|'')*'"
    return t

# Comment
def t_COMMENT_BRACE(t):
    r"\{[^}]*\}"
    t.lexer.lineno += t.value.count("\n")


def t_COMMENT_PAREN(t):
    r"\(\*[\s\S]*?\*\)"
    t.lexer.lineno += t.value.count("\n")


def t_COMMENT_LINE(t):
    r"//[^\n]*"


def t_ID(t):
    r"[A-Za-z_][A-Za-z0-9_]*"
    t.type = reserved.get(t.value.upper(), "ID")
    return t


def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


t_ignore = " \t\r"


def t_error(t):
    message = (
        f"Lexical error: illegal character {t.value[0]!r} "
        f"at line {t.lexer.lineno}"
    )
    lexical_errors.append(message)
    print(message)
    t.lexer.skip(1)


lexer = lex.lex()


# Tokenize Helper
def tokenize(source_code):
    """Mengembalikan tuple (daftar_token, daftar_lexical_error)."""
    lexical_errors.clear()
    lexer.lineno = 1
    lexer.input(source_code)
    token_list = []
    while True:
        tok = lexer.token()
        if tok is None:
            break
        token_list.append(tok)
    return token_list, list(lexical_errors)


"""
PARSER / SYNTAX ANALYZER (PLY Yacc)
"""
syntax_errors = []

# Precedence
precedence = (
    ("nonassoc", "LOWER_THAN_ELSE"),
    ("nonassoc", "ELSE"),
    ("left", "OR"),
    ("left", "AND"),
    ("right", "NOT"),
    ("nonassoc", "EQ", "NE", "LT", "LE", "GT", "GE"),
    ("left", "PLUS", "MINUS"),
    ("left", "MULTIPLY", "DIVIDE", "DIV", "MOD"),
    ("right", "UMINUS", "UPLUS"),
)


# Struktur utama program Pascal-like
def p_program(p):
    "program : PROGRAM ID SEMICOLON var_section compound_stmt DOT"
    p[0] = ("PROGRAM", p[2], p[4], p[5])


# Bagian deklarasi VAR (opsional, misalnya Hello.pas tidak memiliki VAR)
def p_var_section(p):
    """var_section : VAR var_decl_list
                   | empty"""
    p[0] = p[2] if len(p) == 3 else []


def p_var_decl_list(p):
    """var_decl_list : var_decl_list var_decl
                     | var_decl"""
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]


def p_var_decl(p):
    "var_decl : id_list COLON type_spec SEMICOLON"
    p[0] = ("VAR_DECL", p[1], p[3])


def p_id_list(p):
    """id_list : id_list COMMA ID
               | ID"""
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]


def p_type_spec(p):
    """type_spec : INTEGER
                 | REAL"""
    p[0] = p[1].upper()


# BEGIN ... END
def p_compound_stmt(p):
    "compound_stmt : BEGIN stmt_list END"
    p[0] = ("BLOCK", p[2])


# Daftar Statement
def p_stmt_list(p):
    """stmt_list : stmt_list SEMICOLON stmt
                 | stmt"""
    if len(p) == 4:
        p[0] = p[1]
        if p[3] is not None:
            p[0].append(p[3])
    else:
        p[0] = [] if p[1] is None else [p[1]]


def p_stmt(p):
    """stmt : assignment_stmt
            | if_stmt
            | for_stmt
            | while_stmt
            | write_stmt
            | compound_stmt
            | empty"""
    p[0] = p[1]


# Assignment (:=)
def p_assignment_stmt(p):
    "assignment_stmt : ID ASSIGN expr"
    p[0] = ("ASSIGN", p[1], p[3])


# Percabangan IF ... THEN ... [ELSE ...]
def p_if_stmt_no_else(p):
    "if_stmt : IF expr THEN stmt %prec LOWER_THAN_ELSE"
    p[0] = ("IF", p[2], p[4], None)


def p_if_stmt_else(p):
    "if_stmt : IF expr THEN stmt ELSE stmt"
    p[0] = ("IF", p[2], p[4], p[6])


# Perulangan FOR ... TO/DOWNTO ... DO ...
def p_for_stmt(p):
    """for_stmt : FOR ID ASSIGN expr TO expr DO stmt
                | FOR ID ASSIGN expr DOWNTO expr DO stmt"""
    direction = p[5].upper()
    p[0] = ("FOR", p[2], p[4], direction, p[6], p[8])


# Perulangan WHILE ... DO ...
def p_while_stmt(p):
    "while_stmt : WHILE expr DO stmt"
    p[0] = ("WHILE", p[2], p[4])


# Output WRITE dan WRITELN
def p_write_stmt(p):
    """write_stmt : WRITE LPAREN arg_list RPAREN
                  | WRITE LPAREN RPAREN
                  | WRITE
                  | WRITELN LPAREN arg_list RPAREN
                  | WRITELN LPAREN RPAREN
                  | WRITELN"""
    keyword = p[1].upper()
    args = p[3] if len(p) == 5 else []
    p[0] = (keyword, args)


def p_arg_list(p):
    """arg_list : arg_list COMMA arg_item
                | arg_item"""
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]


def p_arg_item(p):
    "arg_item : expr"
    p[0] = p[1]


# Ekspresi aritmatika dan logika
def p_expr_binop(p):
    """expr : expr PLUS expr
            | expr MINUS expr
            | expr MULTIPLY expr
            | expr DIVIDE expr
            | expr DIV expr
            | expr MOD expr
            | expr AND expr
            | expr OR expr"""
    op = p[2].upper() if isinstance(p[2], str) else p[2]
    p[0] = ("BINOP", op, p[1], p[3])


# Ekspresi relasional
def p_expr_relop(p):
    """expr : expr EQ expr
            | expr NE expr
            | expr LT expr
            | expr LE expr
            | expr GT expr
            | expr GE expr"""
    p[0] = ("RELOP", p[2], p[1], p[3])


# Ekspresi unary (-, +, NOT)
def p_expr_unary(p):
    """expr : MINUS expr %prec UMINUS
            | PLUS expr %prec UPLUS
            | NOT expr"""
    p[0] = ("UNARY", p[1].upper(), p[2])


def p_expr_group(p):
    "expr : LPAREN expr RPAREN"
    p[0] = p[2]


def p_expr_number(p):
    "expr : NUMBER"
    p[0] = ("NUM", p[1])


def p_expr_string(p):
    "expr : STRING"
    p[0] = ("STRING", p[1][1:-1].replace("''", "'"))


def p_expr_id(p):
    "expr : ID"
    p[0] = ("VAR", p[1])


def p_empty(p):
    "empty :"
    pass


def p_error(p):
    if p is None:
        message = "Syntax error: unexpected end of input (EOF)"
    else:
        message = (
            f"Syntax error: unexpected token {p.type} ({p.value!r}) "
            f"at line {p.lineno}"
        )
    syntax_errors.append(message)
    print(message)


parser = yacc.yacc(write_tables=False, debug=False)


def parse(source_code, debug=False):
    lexical_errors.clear()
    syntax_errors.clear()
    lexer.lineno = 1
    ast = parser.parse(source_code, lexer=lexer, debug=debug)
    
    if lexical_errors or syntax_errors:
        return None
    return ast


"""
INTERPRETER / RUNTIME
"""


class PascalRuntimeError(Exception):
    """Exception khusus untuk kesalahan saat eksekusi program Pascal-like."""


class PascalInterpreter:
    """
    Tree-walking interpreter untuk AST hasil parse().
    Menyimpan output di self.output_buffer agar mudah dipakai oleh Console maupun UI.
    """

    def __init__(
        self,
        ast,
        stream_to_stdout=True,
        pascal_real_format=True,
        max_steps=100_000,
    ):
        self.ast = ast
        self.stream_to_stdout = stream_to_stdout
        self.pascal_real_format = pascal_real_format
        self.max_steps = max_steps

        self.program_name = None
        self.var_types = {}
        self.vars = {}
        self.output_buffer = []
        self.runtime_errors = []
        self._steps = 0

    @staticmethod
    def _is_int(value):
        return isinstance(value, int) and not isinstance(value, bool)

    @staticmethod
    def _is_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    @staticmethod
    def _type_name(value):
        if isinstance(value, bool):
            return "BOOLEAN"
        if isinstance(value, int):
            return "INTEGER"
        if isinstance(value, float):
            return "REAL"
        if isinstance(value, str):
            return "STRING"
        return type(value).__name__.upper()

    def _check_step(self):
        self._steps += 1
        if self._steps > self.max_steps:
            raise PascalRuntimeError(
                f"Runtime error: maximum execution steps ({self.max_steps}) exceeded "
                "(possible infinite loop)."
            )

    def _emit(self, text):
        self.output_buffer.append(text)
        if self.stream_to_stdout:
            sys.stdout.write(text)
            sys.stdout.flush()

    def _format_value(self, value):
        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"
        if isinstance(value, float):
            if self.pascal_real_format and math.isfinite(value):
                mantissa, exp = f"{value:.16E}".split("E")
                sign = exp[0]
                exp_digits = exp[1:].zfill(3)
                return f"{mantissa}E{sign}{exp_digits}"
            return str(value)
        return str(value)

    def declare_vars(self, var_decls):
        for decl in var_decls:
            _, id_list, var_type = decl
            norm_type = var_type.upper()
            for name in id_list:
                key = name.upper()
                if key in self.var_types:
                    raise PascalRuntimeError(
                        f"Runtime error: duplicate variable declaration '{name}'."
                    )
                self.var_types[key] = norm_type
                self.vars[key] = None

    def assign(self, name, value):
        key = name.upper()
        if key not in self.var_types:
            raise PascalRuntimeError(
                f"Runtime error: undeclared variable '{name}'."
            )

        expected_type = self.var_types[key]
        if expected_type == "INTEGER":
            if not self._is_int(value):
                raise PascalRuntimeError(
                    f"Runtime error: cannot assign {self._type_name(value)} "
                    f"to INTEGER variable '{name}'."
                )
            self.vars[key] = value
        elif expected_type == "REAL":
            if not self._is_number(value):
                raise PascalRuntimeError(
                    f"Runtime error: cannot assign {self._type_name(value)} "
                    f"to REAL variable '{name}'."
                )
            self.vars[key] = float(value)
        else:
            raise PascalRuntimeError(
                f"Runtime error: unsupported variable type '{expected_type}' "
                f"for '{name}'."
            )

    def eval_expr(self, expr):
        node_type = expr[0]

        if node_type == "NUM":
            return expr[1]

        if node_type == "STRING":
            return expr[1]

        if node_type == "VAR":
            name = expr[1]
            key = name.upper()
            if key not in self.var_types:
                raise PascalRuntimeError(
                    f"Runtime error: undeclared variable '{name}'."
                )
            value = self.vars[key]
            if value is None:
                raise PascalRuntimeError(
                    f"Runtime error: variable '{name}' is used before being assigned."
                )
            return value

        if node_type == "UNARY":
            _, op, operand_expr = expr
            val = self.eval_expr(operand_expr)
            if op == "-":
                if not self._is_number(val):
                    raise PascalRuntimeError(
                        f"Runtime error: unary '-' requires a number, got {self._type_name(val)}."
                    )
                return -val
            if op == "+":
                if not self._is_number(val):
                    raise PascalRuntimeError(
                        f"Runtime error: unary '+' requires a number, got {self._type_name(val)}."
                    )
                return +val
            if op == "NOT":
                if not isinstance(val, bool):
                    raise PascalRuntimeError(
                        f"Runtime error: 'NOT' requires a BOOLEAN, got {self._type_name(val)}."
                    )
                return not val
            raise PascalRuntimeError(
                f"Runtime error: unknown unary operator '{op}'."
            )

        if node_type == "BINOP":
            _, op, left_expr, right_expr = expr

            if op == "AND":
                left = self.eval_expr(left_expr)
                if not isinstance(left, bool):
                    raise PascalRuntimeError(
                        f"Runtime error: 'AND' requires BOOLEAN operands, got {self._type_name(left)}."
                    )
                if not left:
                    return False
                right = self.eval_expr(right_expr)
                if not isinstance(right, bool):
                    raise PascalRuntimeError(
                        f"Runtime error: 'AND' requires BOOLEAN operands, got {self._type_name(right)}."
                    )
                return right

            if op == "OR":
                left = self.eval_expr(left_expr)
                if not isinstance(left, bool):
                    raise PascalRuntimeError(
                        f"Runtime error: 'OR' requires BOOLEAN operands, got {self._type_name(left)}."
                    )
                if left:
                    return True
                right = self.eval_expr(right_expr)
                if not isinstance(right, bool):
                    raise PascalRuntimeError(
                        f"Runtime error: 'OR' requires BOOLEAN operands, got {self._type_name(right)}."
                    )
                return right

            left = self.eval_expr(left_expr)
            right = self.eval_expr(right_expr)

            if op == "+":
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
                if not (self._is_number(left) and self._is_number(right)):
                    raise PascalRuntimeError(
                        f"Runtime error: incompatible types for '+' "
                        f"({self._type_name(left)} and {self._type_name(right)})."
                    )
                return left + right

            if op == "-":
                if not (self._is_number(left) and self._is_number(right)):
                    raise PascalRuntimeError(
                        f"Runtime error: '-' requires numeric operands, "
                        f"got {self._type_name(left)} and {self._type_name(right)}."
                    )
                return left - right

            if op == "*":
                if not (self._is_number(left) and self._is_number(right)):
                    raise PascalRuntimeError(
                        f"Runtime error: '*' requires numeric operands, "
                        f"got {self._type_name(left)} and {self._type_name(right)}."
                    )
                return left * right

            if op == "/":
                if not (self._is_number(left) and self._is_number(right)):
                    raise PascalRuntimeError(
                        f"Runtime error: '/' requires numeric operands, "
                        f"got {self._type_name(left)} and {self._type_name(right)}."
                    )
                if right == 0:
                    raise PascalRuntimeError("Runtime error: division by zero.")
                return float(left) / float(right)

            if op == "DIV":
                if not (self._is_int(left) and self._is_int(right)):
                    raise PascalRuntimeError(
                        f"Runtime error: 'DIV' requires INTEGER operands, "
                        f"got {self._type_name(left)} and {self._type_name(right)}."
                    )
                if right == 0:
                    raise PascalRuntimeError("Runtime error: integer division by zero.")
                # Pembagian integer Pascal membulatkan menuju nol
                q = abs(left) // abs(right)
                return -q if (left < 0) ^ (right < 0) else q

            if op == "MOD":
                if not (self._is_int(left) and self._is_int(right)):
                    raise PascalRuntimeError(
                        f"Runtime error: 'MOD' requires INTEGER operands, "
                        f"got {self._type_name(left)} and {self._type_name(right)}."
                    )
                if right == 0:
                    raise PascalRuntimeError("Runtime error: modulo by zero.")
                q = abs(left) // abs(right)
                q = -q if (left < 0) ^ (right < 0) else q
                return left - q * right

            raise PascalRuntimeError(
                f"Runtime error: unknown binary operator '{op}'."
            )

        if node_type == "RELOP":
            _, op, left_expr, right_expr = expr
            left = self.eval_expr(left_expr)
            right = self.eval_expr(right_expr)

            numeric_pair = self._is_number(left) and self._is_number(right)
            string_pair = isinstance(left, str) and isinstance(right, str)
            bool_eq_pair = (
                isinstance(left, bool)
                and isinstance(right, bool)
                and op in ("=", "<>")
            )

            if not (numeric_pair or string_pair or bool_eq_pair):
                raise PascalRuntimeError(
                    f"Runtime error: incompatible types for '{op}' "
                    f"({self._type_name(left)} and {self._type_name(right)})."
                )

            if op == "=":
                return left == right
            if op == "<>":
                return left != right
            if op == "<":
                return left < right
            if op == "<=":
                return left <= right
            if op == ">":
                return left > right
            if op == ">=":
                return left >= right

            raise PascalRuntimeError(
                f"Runtime error: unknown relational operator '{op}'."
            )

        raise PascalRuntimeError(
            f"Runtime error: unknown expression node '{node_type}'."
        )

    def exec_stmt(self, stmt):
        if stmt is None:
            return

        self._check_step()
        node_type = stmt[0]

        if node_type == "BLOCK":
            for sub_stmt in stmt[1]:
                self.exec_stmt(sub_stmt)
            return

        if node_type == "ASSIGN":
            _, name, expr = stmt
            value = self.eval_expr(expr)
            self.assign(name, value)
            return

        if node_type == "IF":
            _, cond_expr, then_stmt, else_stmt = stmt
            cond = self.eval_expr(cond_expr)
            if not isinstance(cond, bool):
                raise PascalRuntimeError(
                    f"Runtime error: IF condition must be BOOLEAN, got {self._type_name(cond)}."
                )
            if cond:
                self.exec_stmt(then_stmt)
            elif else_stmt is not None:
                self.exec_stmt(else_stmt)
            return

        if node_type == "FOR":
            _, var_name, start_expr, direction, end_expr, body = stmt
            key = var_name.upper()
            if key not in self.var_types:
                raise PascalRuntimeError(
                    f"Runtime error: undeclared loop variable '{var_name}'."
                )
            if self.var_types[key] != "INTEGER":
                raise PascalRuntimeError(
                    f"Runtime error: FOR loop variable '{var_name}' must be INTEGER."
                )

            start_val = self.eval_expr(start_expr)
            end_val = self.eval_expr(end_expr)
            if not (self._is_int(start_val) and self._is_int(end_val)):
                raise PascalRuntimeError(
                    "Runtime error: FOR loop bounds must be INTEGER."
                )

            if direction == "TO":
                loop_range = range(start_val, end_val + 1)
            else:
                loop_range = range(start_val, end_val - 1, -1)

            for i in loop_range:
                self._check_step()
                self.assign(var_name, i)
                self.exec_stmt(body)
            return

        if node_type == "WHILE":
            _, cond_expr, body = stmt
            while True:
                self._check_step()
                cond = self.eval_expr(cond_expr)
                if not isinstance(cond, bool):
                    raise PascalRuntimeError(
                        f"Runtime error: WHILE condition must be BOOLEAN, got {self._type_name(cond)}."
                    )
                if not cond:
                    break
                self.exec_stmt(body)
            return

        if node_type in ("WRITE", "WRITELN"):
            _, args = stmt
            parts = [self._format_value(self.eval_expr(arg)) for arg in args]
            text = "".join(parts)
            if node_type == "WRITELN":
                text += "\n"
            self._emit(text)
            return

        raise PascalRuntimeError(
            f"Runtime error: unknown statement node '{node_type}'."
        )

    def run(self):
        self.var_types = {}
        self.vars = {}
        self.output_buffer = []
        self.runtime_errors = []
        self._steps = 0

        if not self.ast or self.ast[0] != "PROGRAM":
            message = "Runtime error: invalid AST root node."
            self.runtime_errors.append(message)
            raise PascalRuntimeError(message)

        _, self.program_name, var_decls, body = self.ast

        try:
            self.declare_vars(var_decls)
            self.exec_stmt(body)
        except PascalRuntimeError as err:
            self.runtime_errors.append(str(err))
            raise

        return "".join(self.output_buffer)


def run_pascal(
    source_code,
    stream_to_stdout=False,
    pascal_real_format=True,
    max_steps=100_000,
):
    ast = parse(source_code)
    result = {
        "success": False,
        "ast": ast,
        "output": "",
        "variables": {},
        "lexical_errors": list(lexical_errors),
        "syntax_errors": list(syntax_errors),
        "runtime_errors": [],
    }

    if ast is None:
        return result

    interpreter = PascalInterpreter(
        ast,
        stream_to_stdout=stream_to_stdout,
        pascal_real_format=pascal_real_format,
        max_steps=max_steps,
    )
    try:
        output = interpreter.run()
        result["success"] = True
        result["output"] = output
        result["variables"] = dict(interpreter.vars)
    except PascalRuntimeError as err:
        result["output"] = "".join(interpreter.output_buffer)
        result["runtime_errors"] = [str(err)]
        result["variables"] = dict(interpreter.vars)

    return result


if __name__ == "__main__":

    if len(sys.argv) >= 2:
        # Console Mode: python Pascal.py NamaFile.pas
        file_path = sys.argv[1]
        with open(file_path, "r", encoding="utf-8") as source_file:
            source_code = source_file.read()

        result = run_pascal(
            source_code,
            stream_to_stdout=True,
            pascal_real_format=True,
        )
        if not result["success"]:
            for err in result["runtime_errors"]:
                print(err)
            sys.exit(1)
    else:
        with open("sample.txt", "r", encoding="utf-8") as source_file:
            source_code = source_file.read()

        print("SOURCE CODE:")
        print(source_code)

        print("\nTOKENS:")
        print(f"{'TOKEN TYPE':<12} {'TOKEN VALUE':<22} {'LINE':>4}")
        print("-" * 42)

        lexer.lineno = 1
        lexer.input(source_code)

        while True:
            token = lexer.token()

            if token is None:
                break

            print(
                f"{token.type:<12} "
                f"{token.value:<22} "
                f"{token.lineno:>4}"
            )

        # Testing
        print("\nAST (HASIL PARSER):")
        ast = parse(source_code)
        if ast is not None:
            pprint(ast)
            print("\nOUTPUT (HASIL INTERPRETER):")
            interpreter = PascalInterpreter(
                ast,
                stream_to_stdout=True,
                pascal_real_format=True,
            )
            try:
                interpreter.run()
            except PascalRuntimeError as err:
                print(err)
        else:
            print("Parsing gagal karena ada error di atas.")