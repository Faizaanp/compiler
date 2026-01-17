"""
This module converts tokens into an abstract syntax tree (AST).
"""

from dataclasses import dataclass
from lexer import Token, TokenType
import typing 


@dataclass
class Constant:
    value: int

@dataclass
class Return:
    exp: 'Constant'

@dataclass
class Function:
    name: str
    body: 'Return'

@dataclass
class program:
    functions: 'Function'


class parser:
    
    def __init__(self, tokens: typing.List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def current_token(self) -> typing.Optional[Token]:
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def advance(self) -> Token:
        token = self.current_token()
        if token is None:
            raise Exception("Unexpected end of input")
        self.position += 1
        return token
    
    def expect_token(self, expected_type: TokenType) -> Token:
        Token = self.current_token()
        if Token is None:
            raise Exception(f"Expected token type {expected_type}, got EOF")
        if Token.type != expected_type:
            raise Exception(f"Expected token type {expected_type}, got {Token}")
        return self.advance()

    def consume_token(self,expected_type: TokenType = None) -> Token:
        token = self.current_token()
        if token is None or token.type != expected_type:
            raise Exception(f"Expected token type {expected_type}, got {token}")
        self.position += 1
        return token

    def parse_statement(self) -> Return:
        self.expect_token(TokenType.RETURN)
        exp = self.parse_expression()
        self.expect_token(TokenType.SEMICOLON)
        return Return(exp=exp)

    def parse_expression(self) -> Constant:
        return self.parse_int()
    
    def parse_int(self) -> Constant:
        const_token = self.expect_token(TokenType.CONSTANT)
        return Constant(value=int(const_token.value))

    def parse_function(self) -> Function:
        self.expect_token(TokenType.INT)
        name_token = self.expect_token(TokenType.IDENTIFIER)
        self.expect_token(TokenType.OPEN_PARA)
        self.expect_token(TokenType.VOID)
        self.expect_token(TokenType.CLOSE_PARA)
        self.expect_token(TokenType.OPEN_BRACE)
        body = self.parse_statement()
        self.expect_token(TokenType.CLOSE_BRACE)
        return Function(name=name_token.value, body=body)
    
    def parse_program(self) -> program:
        function = self.parse_function()
        self.expect_token(TokenType.EOF)
        return program(functions=function)
    

def pretty_print_ast(node, indent: int =0):
    prefix = ' ' * indent
    
    if isinstance(node, program):
        return f"{prefix}Program:\n{pretty_print_ast(node.functions, indent + 2)}"
    elif isinstance(node, Function):
        return f"{prefix}Function: {node.name}\n{pretty_print_ast(node.body, indent + 2)}"
    elif isinstance(node, Return):
        return f"{prefix}Return:\n{pretty_print_ast(node.exp, indent + 2)}"
    elif isinstance(node, Constant):
        return f"{prefix}Constant: {node.value}"
    return f"{prefix}{node}"

def parse(tokens):
    """    
    Args:
        tokens: List of tokens from the lexer
        
    Returns:
        Abstract syntax tree (AST)
        
    Raises:
        Exception: If parsing fails
    """
    # todo
    try:
        parser_instance = parser(tokens)
        ast = parser_instance.parse_program()
        return ast
    except Exception as e:
        raise Exception(f"Parsing error: {e}")