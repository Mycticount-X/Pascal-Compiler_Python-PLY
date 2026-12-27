"""
Python Interpreter
Compilation Technique
Language: Pascal-like
"""


"""
LEXICAL ANALYZER
"""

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


if __name__ == "__main__":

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
    else:
        print("Parsing gagal karena ada error di atas.")