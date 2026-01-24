"""
This module tokenizes C source code.
"""
import re 
from enum import Enum, auto
import dataclasses
import typing



class TokenType(Enum):

    INT = auto()
    RETURN = auto()
    VOID = auto()

    IDENTIFIER = auto()
    CONSTANT = auto()

    OPEN_PARA = auto()
    CLOSE_PARA = auto()
    OPEN_BRACE = auto()
    CLOSE_BRACE = auto()
    SEMICOLON = auto()

    TILDE = auto()
    MINUS = auto()
    DECREMENT = auto()
    
    PLUS = auto()
    ASTERISK = auto()
    SLASH = auto()
    PERCENT = auto()

    AMPERSAND = auto()
    CARET = auto() # ^
    PIPE = auto() # |
    LSHIFT = auto()
    RSHIFT = auto()

    LOGICAL_AND = auto()
    LOGICAL_OR = auto()
    EXCLAMATION = auto()

    EQUALS_TO = auto()
    NOT_EQUALS = auto()
    LESS_THAN = auto()
    GREATER_THAN = auto()
    LESS_EQUAL = auto()
    GREATER_EQUAL = auto()

    ASSIGN = auto()
    PLUS_ASSIGN = auto()
    MINUS_ASSIGN = auto()
    MULTIPLY_ASSIGN = auto()
    DIVIDE_ASSIGN = auto()
    REMAINDER_ASSIGN = auto()
    PIPE_ASSIGN = auto()
    AMPERSAND_ASSIGN = auto()
    CARET_ASSIGN = auto()
    LSHIFT_ASSIGN = auto()
    RSHIFT_ASSIGN = auto()
    INCREMENT = auto()

    IF = auto()
    ELSE = auto()
    GOTO = auto()
    QUESTION = auto()
    COLON = auto()

    DO = auto()
    WHILE = auto()
    FOR = auto()
    BREAK = auto()
    CONTINUE = auto()

    SWITCH = auto()
    CASE = auto()
    DEFAULT = auto()

    EOF = auto()

@dataclasses.dataclass
class Token:
    type: TokenType
    value: typing.Optional[str] = None

    def __repr__(self):
        if self.value:
            return f"Token({self.type}, {self.value})"
        return f"Token({self.type})"
    

class Lexer:

    KEYWORDS = {
        'int': TokenType.INT,
        'return': TokenType.RETURN,
        'void': TokenType.VOID,
        'if': TokenType.IF,
        'else': TokenType.ELSE,
        'goto': TokenType.GOTO,
        '?': TokenType.QUESTION,
        ':': TokenType.COLON,
        'do': TokenType.DO,
        'while': TokenType.WHILE,
        'for': TokenType.FOR,
        'break': TokenType.BREAK,
        'continue': TokenType.CONTINUE,
        'switch': TokenType.SWITCH,
        'case': TokenType.CASE,
        'default': TokenType.DEFAULT,
    }

    TOKEN_PATTERNS = [
        (r'&&', 'LOGICAL_AND'),
        (r'\|\|', 'LOGICAL_OR'),
        (r'<<', 'LSHIFT'),
        (r'>>', 'RSHIFT'),
        (r'==', 'EQUALS_TO'),
        (r'!=', 'NOT_EQUALS'),
        (r'<=', 'LESS_EQUAL'),
        (r'>=', 'GREATER_EQUAL'),
        (r'<', 'LESS_THAN'),
        (r'>', 'GREATER_THAN'),
        (r'--', 'DECREMENT'),
        (r'\+=', 'PLUS_ASSIGN'),
        (r'-=', 'MINUS_ASSIGN'),
        (r'\*=', 'MULTIPLY_ASSIGN'),
        (r'/=', 'DIVIDE_ASSIGN'),
        (r'%=', 'REMAINDER_ASSIGN'),
        (r'&=', 'AMPERSAND_ASSIGN'),
        (r'\|=', 'PIPE_ASSIGN'),
        (r'\^=', 'CARET_ASSIGN'),
        (r'<<=', 'LSHIFT_ASSIGN'),
        (r'>>=', 'RSHIFT_ASSIGN'),
        (r'\+\+', 'INCREMENT'),
        (r'-', 'MINUS'),
        (r'~', 'TILDE'),
        (r'\+', 'PLUS'),
        (r'\*', 'ASTERISK'),
        (r'/', 'SLASH'),
        (r'%', 'PERCENT'),
        (r'!', 'EXCLAMATION'),
        (r'&', 'AMPERSAND'),
        (r'\^', 'CARET'),
        (r'\|', 'PIPE'),
        (r'\?', 'QUESTION'),
        (r':', 'COLON'),
        (r'[a-zA-Z_]\w*', 'IDENTIFIER_OR_KEYWORD'),
        (r'[0-9]+', 'CONSTANT'),
        (r'\(', 'OPEN_PAREN'),
        (r'\)', 'CLOSE_PAREN'),
        (r'\{', 'OPEN_BRACE'),
        (r'\}', 'CLOSE_BRACE'),
        (r';', 'SEMICOLON'),
        (r'=', 'ASSIGN'),
    ]

    def __init__(self, source_code: str):
        self.source_code = source_code
        self.position = 0
        self.tokens: list[Token] = []

    def error (self, message: str):
        raise Exception(f"Lexing error at position {self.position}: {message}")
    
    def skip_whitespace(self):
        while self.position < len(self.source_code) and self.source_code[self.position].isspace():
            self.position += 1
    
    def is_word_boundary(self, pos: int) -> bool:
        if pos >= len(self.source_code):
            return True
        char = self.source_code[pos]
        return not (char.isalnum() or char == '_')
    
    def match_token(self) -> typing.Optional[Token]:
        for pattern, Token_type in self.TOKEN_PATTERNS:
            regex = re.compile(pattern)
            match = regex.match(self.source_code, self.position)

            if match:
                matched_text = match.group(0)
                end_pos = match.end()

                if Token_type in ['IDENTIFIER_OR_KEYWORD', 'CONSTANT']:
                    if not self.is_word_boundary(end_pos):
                        continue
                
                self.position = end_pos

                if Token_type == 'IDENTIFIER_OR_KEYWORD':
                    if matched_text in self.KEYWORDS:
                        return Token(self.KEYWORDS[matched_text])
                    else:
                        return Token(TokenType.IDENTIFIER, matched_text)
                elif Token_type == 'CONSTANT':
                    return Token(TokenType.CONSTANT, matched_text)
                
                else:
                    token_type_map = {
                        'OPEN_PAREN': TokenType.OPEN_PARA,
                        'CLOSE_PAREN': TokenType.CLOSE_PARA,
                        'OPEN_BRACE': TokenType.OPEN_BRACE,
                        'CLOSE_BRACE': TokenType.CLOSE_BRACE,
                        'SEMICOLON': TokenType.SEMICOLON,
                        'TILDE': TokenType.TILDE,
                        'MINUS': TokenType.MINUS,
                        'DECREMENT': TokenType.DECREMENT,
                        'PLUS': TokenType.PLUS,
                        'ASTERISK': TokenType.ASTERISK,
                        'SLASH': TokenType.SLASH,
                        'PERCENT': TokenType.PERCENT,
                        'AMPERSAND': TokenType.AMPERSAND,
                        'CARET': TokenType.CARET,
                        'PIPE': TokenType.PIPE,
                        'LSHIFT': TokenType.LSHIFT,
                        'RSHIFT': TokenType.RSHIFT,
                        'LOGICAL_AND': TokenType.LOGICAL_AND,
                        'LOGICAL_OR': TokenType.LOGICAL_OR,
                        'EXCLAMATION': TokenType.EXCLAMATION,
                        'EQUALS_TO': TokenType.EQUALS_TO,
                        'NOT_EQUALS': TokenType.NOT_EQUALS,
                        'LESS_THAN': TokenType.LESS_THAN,
                        'GREATER_THAN': TokenType.GREATER_THAN,
                        'LESS_EQUAL': TokenType.LESS_EQUAL,
                        'GREATER_EQUAL': TokenType.GREATER_EQUAL,
                        'ASSIGN': TokenType.ASSIGN,
                        'PLUS_ASSIGN': TokenType.PLUS_ASSIGN,
                        'MINUS_ASSIGN': TokenType.MINUS_ASSIGN,
                        'MULTIPLY_ASSIGN': TokenType.MULTIPLY_ASSIGN,
                        'DIVIDE_ASSIGN': TokenType.DIVIDE_ASSIGN,
                        'REMAINDER_ASSIGN': TokenType.REMAINDER_ASSIGN,
                        'AMPERSAND_ASSIGN': TokenType.AMPERSAND_ASSIGN,
                        'PIPE_ASSIGN': TokenType.PIPE_ASSIGN,
                        'CARET_ASSIGN': TokenType.CARET_ASSIGN,
                        'LSHIFT_ASSIGN': TokenType.LSHIFT_ASSIGN,
                        'RSHIFT_ASSIGN': TokenType.RSHIFT_ASSIGN,
                        'INCREMENT': TokenType.INCREMENT,
                        'QUESTION': TokenType.QUESTION,
                        'COLON': TokenType.COLON,
                    }
                    return Token(token_type_map[Token_type])
        return None
    
    def tokenize(self) -> list[Token]:
        while self.position < len(self.source_code):
            self.skip_whitespace()
            if self.position >= len(self.source_code):
                break
            
            token = self.match_token()
            if token is None:
                char = self.source_code[self.position]
                self.error(f"Unrecognized token: {char}")
            
            self.tokens.append(token)
        
        self.tokens.append(Token(TokenType.EOF))
        return self.tokens
    

def lex(source_code):
    """
    
    Args:
        source_code: String containing preprocessed C source code
        
    Returns:
        List of tokens
        
    Raises:
        Exception: If lexing fails
    """
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()
    return tokens
