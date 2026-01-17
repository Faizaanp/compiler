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
    exp: Constant

@dataclass
class Function:
    name: str
    body: Return

@dataclass
class program:
    functions: Function


class parser:
    
    def __init__(self, tokens: typing.List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def current_token(self) -> typing.Optional[Token]:
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def consume_token(self,expected_type: TokenType = None) -> Token:
        token = self.current_token()
        if token is None or token.type != expected_type:
            raise Exception(f"Expected token type {expected_type}, got {token}")
        self.position += 1
        return token

    def parse_statement(self) -> Return:
        self.consume_token(TokenType.RETURN)
        exp = self.parse_expression()
        self.consume_token(TokenType.SEMICOLON)
        return Return(exp=exp)

    def parse_expression(self) -> Constant:
        token = self.consume_token(TokenType.CONSTANT)
        return Constant(value=int(token.value))

    def parse_function(self) -> Function:
        self.consume_token(TokenType.INT)
        name_token = self.consume_token(TokenType.IDENTIFIER)
        self.consume_token(TokenType.OPEN_PARA)
        self.consume_token(TokenType.VOID)
        self.consume_token(TokenType.CLOSE_PARA)
        self.consume_token(TokenType.OPEN_BRACE)
        body = self.parse_statement()
        self.consume_token(TokenType.CLOSE_BRACE)
        return Function(name=name_token.value, body=body)
    
    def parse_program(self) -> 'program':
        function = self.parse_function()
        self.consume_token(TokenType.EOF)
        return program(functions=function)
    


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
    parser_instance = parser(tokens)
    ast = parser_instance.parse_program()
    return ast
