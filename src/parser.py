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
class Complement:
    pass

@dataclass
class Negate:
    pass

@dataclass
class Exclamation:
    pass

UnaryOp = typing.Union[Complement, Negate, Exclamation]

@dataclass
class UnaryExpression:
    operator: UnaryOp
    operand: 'Expression'

@dataclass
class Add:
    pass

@dataclass
class Subtract:
    pass

@dataclass
class Multiply:
    pass

@dataclass
class Divide:
    pass

@dataclass
class Remainder:
    pass

@dataclass
class BitwiseAnd:
    pass

@dataclass
class BitwiseOr:
    pass

@dataclass
class BitwiseXor:
    pass

@dataclass
class LeftShift:
    pass

@dataclass
class RightShift:
    pass

@dataclass
class LogicalAnd:
    pass

@dataclass
class LogicalOr:
    pass   

@dataclass
class Equal:
    pass

@dataclass
class NotEqual:
    pass

@dataclass
class LessThan:
    pass

@dataclass
class LessOrEqual:
    pass

@dataclass
class GreaterThan:
    pass

@dataclass
class GreaterOrEqual:
    pass

BinaryOp = typing.Union[
    Add, Subtract, 
    Multiply, Divide, 
    Remainder, BitwiseAnd, 
    BitwiseOr, BitwiseXor, 
    LeftShift, RightShift,
    LogicalAnd, LogicalOr,
    Equal, NotEqual,
    LessThan, LessOrEqual,
    GreaterThan, GreaterOrEqual
]

@dataclass
class BinaryExpression:
    operator: BinaryOp
    left:  'Expression'
    right: 'Expression'

@dataclass
class Variable:
    name: str

@dataclass
class Assignment:
    left : 'Expression'
    right: 'Expression'

@dataclass
class CompoundAssignment:
    operator: BinaryOp
    left : 'Expression'
    right: 'Expression'

@dataclass
class Prefixop:
    operator: str
    operand: 'Expression'

@dataclass
class Postfixop:
    operator: str
    operand: 'Expression'

@dataclass
class ConditionalExpression:
    condition: 'Expression'
    true_expr: 'Expression'
    false_expr: 'Expression'

Expression = typing.Union[
    Constant, UnaryExpression, 
    BinaryExpression, Variable, 
    Assignment, CompoundAssignment, 
    Prefixop, Postfixop, ConditionalExpression
    ]

@dataclass
class Return:
    exp: 'Expression'

@dataclass
class ExpressionStatement:
    exp: 'Expression'

class Null:
    pass

@dataclass
class If:
    condition: 'Expression'
    then_branch: 'Statement'
    else_branch: typing.Optional['Statement'] = None

@dataclass
class GotoLabel:
    name: str
    statement: "Statement"

@dataclass
class Goto:
    label: str

@dataclass
class Block:
    items: typing.List['BlockItem']

@dataclass
class Compound:
    items: Block

@dataclass
class Break:
    label: str = ""  

@dataclass
class Continue:
    label: str = ""  

@dataclass
class While:
    condition: 'Expression'
    body: 'Statement'
    label: str = ""  

@dataclass
class DoWhile:
    body: 'Statement'
    condition: 'Expression'
    label: str = ""  

@dataclass
class ForInit:
    pass

@dataclass
class InitDecl:
    declaration: 'Declaration'

@dataclass
class InitExp:
    exp: typing.Optional['Expression'] = None

ForInitType = typing.Union[InitDecl, InitExp]

@dataclass
class For:
    init: ForInitType
    condition: typing.Optional['Expression']
    post: typing.Optional['Expression']
    body: 'Statement'
    label: str = ""

@dataclass
class Switch:
    expression: 'Expression'
    body: 'Statement'
    label: str = ""

@dataclass 
class Case:
    value: int
    statement: 'Statement'

@dataclass
class Default:
    statement: 'Statement'

Statement = typing.Union[
    Return, ExpressionStatement, Null, 
    If, GotoLabel, Goto, 
    Compound, While, For, Break, 
    Continue, DoWhile, 
    Switch, Case, Default
]

@dataclass
class Declaration:
    name: str
    initializer: typing.Optional['Expression'] = None

@dataclass
class BlockItemStatement:
    statement: Statement

@dataclass 
class BlockItemDeclaration:
    declaration: Declaration

BlockItem = typing.Union[BlockItemStatement, BlockItemDeclaration]

@dataclass
class Function:
    name: str
    body: Block

@dataclass
class Program:
    functions: 'Function'


class parser:
    
    def __init__(self, tokens: typing.List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def current_token(self) -> typing.Optional[Token]:
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None
    
    def peek(self) -> typing.Optional[Token]:
        return self.current_token()

    def advance(self) -> Token:
        token = self.current_token()
        if token is None:
            raise Exception("Unexpected end of input")
        self.position += 1
        return token
    
    def precedence(self, token_type: TokenType) -> int:
        if token_type in [TokenType.ASTERISK, TokenType.SLASH, TokenType.PERCENT]:
            return 50
        elif token_type in [TokenType.PLUS, TokenType.MINUS]:
            return 45
        elif token_type in [TokenType.LSHIFT, TokenType.RSHIFT]:
            return 40
        elif token_type in [TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL, TokenType.LESS_THAN, TokenType.GREATER_THAN]:
            return 38
        elif token_type in [TokenType.EQUALS_TO, TokenType.NOT_EQUALS]:
            return 36
        elif token_type == TokenType.AMPERSAND:
            return 35
        elif token_type == TokenType.CARET:
            return 33
        elif token_type == TokenType.PIPE:
            return 31
        elif token_type == TokenType.LOGICAL_AND:
            return 25
        elif token_type == TokenType.LOGICAL_OR:
            return 20
        elif token_type == TokenType.QUESTION:
            return 3
        elif token_type in [TokenType.ASSIGN, TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN,
                        TokenType.MULTIPLY_ASSIGN, TokenType.DIVIDE_ASSIGN,
                        TokenType.REMAINDER_ASSIGN, TokenType.AMPERSAND_ASSIGN,
                        TokenType.PIPE_ASSIGN, TokenType.CARET_ASSIGN,
                        TokenType.LSHIFT_ASSIGN, TokenType.RSHIFT_ASSIGN]:
            return 1
        else:
            return 0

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

    def parse_factor(self) -> Expression:
        next_token = self.peek()
        
        if next_token is None:
            raise Exception("Expected expression, got end of input")
        if next_token.type == TokenType.INCREMENT:
            self.advance()
            inner_exp = self.parse_factor()
            return Prefixop(operator='++', operand=inner_exp)
        elif next_token.type == TokenType.DECREMENT:
            self.advance()
            inner_exp = self.parse_factor()
            return Prefixop(operator='--', operand=inner_exp)
        elif next_token.type == TokenType.CONSTANT:
            return self.parse_constant()
        elif next_token.type == TokenType.IDENTIFIER:
            ident_token = self.advance()
            return Variable(name=ident_token.value)
        elif next_token.type in [TokenType.TILDE, TokenType.MINUS, TokenType.EXCLAMATION]:
            operator = self.parse_unop()
            inner_exp = self.parse_factor()
            return UnaryExpression(operator=operator, operand=inner_exp)
        elif next_token.type == TokenType.OPEN_PARA:
            self.advance()
            inner_exp = self.parse_expression(0)
            self.expect_token(TokenType.CLOSE_PARA)
            return inner_exp
        else:
            raise Exception(f"Expected expression, got {next_token.type}")
    
    def parse_expression(self, min_precedence: int = 0) -> Expression:
        left_exp = self.parse_postfix_or_factor()
        next_token = self.peek()

        while (
            next_token is not None and 
            next_token.type in [
                TokenType.PLUS, TokenType.MINUS, 
                TokenType.ASTERISK, TokenType.SLASH, 
                TokenType.PERCENT, TokenType.AMPERSAND,
                TokenType.CARET, TokenType.PIPE,
                TokenType.LSHIFT, TokenType.RSHIFT,
                TokenType.LOGICAL_AND, TokenType.LOGICAL_OR,
                TokenType.EQUALS_TO, TokenType.NOT_EQUALS,
                TokenType.LESS_THAN, TokenType.GREATER_THAN,
                TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL,
                TokenType.ASSIGN,
                TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN,
                TokenType.MULTIPLY_ASSIGN, TokenType.DIVIDE_ASSIGN,
                TokenType.REMAINDER_ASSIGN, TokenType.AMPERSAND_ASSIGN,
                TokenType.PIPE_ASSIGN, TokenType.CARET_ASSIGN,
                TokenType.LSHIFT_ASSIGN, TokenType.RSHIFT_ASSIGN,
                TokenType.QUESTION
                ] and self.precedence(next_token.type) >= min_precedence
        ):
            if next_token.type == TokenType.ASSIGN:
                self.advance()
                right_exp = self.parse_expression(self.precedence(next_token.type))
                left_exp = Assignment(left=left_exp, right=right_exp)
            elif next_token.type == TokenType.QUESTION:
                self.advance()
                true_exp = self.parse_expression(self.precedence(next_token.type))
                self.expect_token(TokenType.COLON)
                false_exp = self.parse_expression(self.precedence(next_token.type))
                left_exp = ConditionalExpression(condition=left_exp, true_expr=true_exp, false_expr=false_exp)
            elif next_token.type in [TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN,
                                      TokenType.MULTIPLY_ASSIGN, TokenType.DIVIDE_ASSIGN,
                                      TokenType.REMAINDER_ASSIGN, TokenType.AMPERSAND_ASSIGN,
                                      TokenType.PIPE_ASSIGN, TokenType.CARET_ASSIGN,
                                      TokenType.LSHIFT_ASSIGN, TokenType.RSHIFT_ASSIGN]:
                op_token = self.advance()
                right_exp = self.parse_expression(self.precedence(next_token.type))
                
                compound_op_map = {
                    TokenType.PLUS_ASSIGN: Add(),
                    TokenType.MINUS_ASSIGN: Subtract(),
                    TokenType.MULTIPLY_ASSIGN: Multiply(),
                    TokenType.DIVIDE_ASSIGN: Divide(),
                    TokenType.REMAINDER_ASSIGN: Remainder(),
                    TokenType.AMPERSAND_ASSIGN: BitwiseAnd(),
                    TokenType.PIPE_ASSIGN: BitwiseOr(),
                    TokenType.CARET_ASSIGN: BitwiseXor(),
                    TokenType.LSHIFT_ASSIGN: LeftShift(),
                    TokenType.RSHIFT_ASSIGN: RightShift(),
                }
                binary_op = compound_op_map[op_token.type]
                left_exp = CompoundAssignment(operator=binary_op, left=left_exp, right=right_exp)
            else:
                operator = self.parse_binop()
                right_exp = self.parse_expression(self.precedence(next_token.type) + 1)
                left_exp = BinaryExpression(operator=operator, left=left_exp, right=right_exp)
            next_token = self.peek()

        return left_exp

    def parse_unop(self) -> UnaryOp:
        token = self.peek()
        
        if token.type == TokenType.TILDE:
            self.advance()
            return Complement()
        elif token.type == TokenType.MINUS:
            self.advance()
            return Negate()
        elif token.type == TokenType.EXCLAMATION:
            self.advance()
            return Exclamation()
        else:
            raise Exception(f"Expected unary operator, got {token.type}")
        
    def parse_binop(self) -> BinaryOp:
        token = self.peek()
        
        if token.type == TokenType.PLUS:
            self.advance()
            return Add()
        elif token.type == TokenType.MINUS:
            self.advance()
            return Subtract()
        elif token.type == TokenType.ASTERISK:
            self.advance()
            return Multiply()
        elif token.type == TokenType.SLASH:
            self.advance()
            return Divide()
        elif token.type == TokenType.PERCENT:
            self.advance()
            return Remainder()
        elif token.type == TokenType.AMPERSAND:
            self.advance()
            return BitwiseAnd()
        elif token.type == TokenType.PIPE:
            self.advance()
            return BitwiseOr()
        elif token.type == TokenType.CARET:
            self.advance()
            return BitwiseXor()
        elif token.type == TokenType.LSHIFT:
            self.advance()
            return LeftShift()
        elif token.type == TokenType.RSHIFT:
            self.advance()
            return RightShift()
        elif token.type == TokenType.LOGICAL_AND:
            self.advance()
            return LogicalAnd()
        elif token.type == TokenType.LOGICAL_OR:
            self.advance()
            return LogicalOr()
        elif token.type == TokenType.EQUALS_TO:
            self.advance()
            return Equal()
        elif token.type == TokenType.NOT_EQUALS:
            self.advance()
            return NotEqual()
        elif token.type == TokenType.LESS_THAN:
            self.advance()
            return LessThan()
        elif token.type == TokenType.GREATER_THAN:
            self.advance()
            return GreaterThan()
        elif token.type == TokenType.LESS_EQUAL:
            self.advance()
            return LessOrEqual()
        elif token.type == TokenType.GREATER_EQUAL:
            self.advance()
            return GreaterOrEqual()
        
        else:
            raise Exception(f"Expected binary operator, got {token.type}")

    def parse_constant(self) -> Constant:
        const_token = self.expect_token(TokenType.CONSTANT)
        return Constant(value=int(const_token.value))

    def parse_block(self) -> Block:
        self.expect_token(TokenType.OPEN_BRACE)
        items = []
        while self.peek() and self.peek().type != TokenType.CLOSE_BRACE:
            block_item = self.parse_block_item()
            items.append(block_item)
        self.expect_token(TokenType.CLOSE_BRACE)
        return Block(items=items)

    def parse_function(self) -> Function:
        self.expect_token(TokenType.INT)
        name_token = self.expect_token(TokenType.IDENTIFIER)
        self.expect_token(TokenType.OPEN_PARA)
        self.expect_token(TokenType.VOID)
        self.expect_token(TokenType.CLOSE_PARA)
        body = self.parse_block()
        return Function(name=name_token.value, body=body)
    
    def parse_program(self) -> Program:
        function = self.parse_function()
        self.expect_token(TokenType.EOF)
        return Program(functions=function)
    
    def parse_declaration(self) -> Declaration:
        self.expect_token(TokenType.INT)
        name_token = self.expect_token(TokenType.IDENTIFIER)
        initializer = None
        if self.peek() and self.peek().type == TokenType.ASSIGN:
            self.advance()
            initializer = self.parse_expression()
        self.expect_token(TokenType.SEMICOLON)
        return Declaration(name=name_token.value, initializer=initializer)
    
    def parse_optional_expression(self, end_token_type: TokenType) -> typing.Optional[Expression]:
        if self.peek() and self.peek().type != end_token_type:
            return self.parse_expression()
        return None

    def parse_statement(self) -> Statement:
        next_token = self.peek()
        
        if next_token.type == TokenType.RETURN:
            self.advance()
            exp = self.parse_expression()
            self.expect_token(TokenType.SEMICOLON)
            return Return(exp=exp)
        elif next_token.type == TokenType.IF:
            self.advance()
            self.expect_token(TokenType.OPEN_PARA)
            condition = self.parse_expression()
            self.expect_token(TokenType.CLOSE_PARA)
            then_branch = self.parse_statement()

            else_branch = None
            if self.peek() and self.peek().type == TokenType.ELSE:
                self.advance()
                else_branch = self.parse_statement()
            return If(condition=condition, then_branch=then_branch, else_branch=else_branch)
        elif next_token.type == TokenType.GOTO:
            self.advance()
            label_token = self.expect_token(TokenType.IDENTIFIER)
            self.expect_token(TokenType.SEMICOLON)
            return Goto(label=label_token.value)
        elif next_token.type == TokenType.SEMICOLON:
            self.advance()
            return Null()
        elif next_token.type == TokenType.OPEN_BRACE:
            block = self.parse_block()
            return Compound(items=block)
        elif next_token.type == TokenType.DO:
            self.advance()
            body = self.parse_statement()
            self.expect_token(TokenType.WHILE)
            self.expect_token(TokenType.OPEN_PARA)
            condition = self.parse_expression()
            self.expect_token(TokenType.CLOSE_PARA)
            self.expect_token(TokenType.SEMICOLON)
            return DoWhile(body=body, condition=condition)
        elif next_token.type == TokenType.FOR:
            self.advance()
            self.expect_token(TokenType.OPEN_PARA)
            if self.peek().type == TokenType.INT:
                init_decl = self.parse_declaration()
                init = InitDecl(declaration=init_decl)
            else:
                init_exp = self.parse_optional_expression(TokenType.SEMICOLON)
                self.expect_token(TokenType.SEMICOLON)
                init = InitExp(exp=init_exp)
            condition = self.parse_optional_expression(TokenType.SEMICOLON)
            self.expect_token(TokenType.SEMICOLON)
            post = self.parse_optional_expression(TokenType.CLOSE_PARA)
            self.expect_token(TokenType.CLOSE_PARA)
            body = self.parse_statement()
            return For(init=init, condition=condition, post=post, body=body)
        elif next_token.type == TokenType.WHILE:
            self.advance()
            self.expect_token(TokenType.OPEN_PARA)
            condition = self.parse_expression()
            self.expect_token(TokenType.CLOSE_PARA)
            body = self.parse_statement()
            return While(condition=condition, body=body)
        elif next_token.type == TokenType.BREAK:
            self.advance()
            self.expect_token(TokenType.SEMICOLON)
            return Break()
        elif next_token.type == TokenType.CONTINUE:
            self.advance()
            self.expect_token(TokenType.SEMICOLON)
            return Continue()
        elif next_token.type == TokenType.SWITCH:
            self.advance()
            self.expect_token(TokenType.OPEN_PARA)
            expression = self.parse_expression()
            self.expect_token(TokenType.CLOSE_PARA)
            body = self.parse_statement()
            return Switch(expression=expression, body=body)
        elif next_token.type == TokenType.CASE:
            self.advance()
            value_token = self.expect_token(TokenType.CONSTANT)
            self.expect_token(TokenType.COLON)
            statement = self.parse_statement()
            return Case(value=int(value_token.value), statement=statement)
        elif next_token.type == TokenType.DEFAULT:
            self.advance()
            self.expect_token(TokenType.COLON)
            statement = self.parse_statement()
            return Default(statement=statement)
        else:
            if next_token.type == TokenType.IDENTIFIER:
                lookahead_pos = self.position + 1
                if (lookahead_pos < len(self.tokens) and 
                    self.tokens[lookahead_pos].type == TokenType.COLON):
                    label_token = self.advance()
                    self.consume_token(TokenType.COLON)
                    statement = self.parse_statement()
                    return GotoLabel(name=label_token.value, statement=statement)
            exp = self.parse_expression()
            self.expect_token(TokenType.SEMICOLON)
            return ExpressionStatement(exp=exp)
        
    def parse_block_item(self) -> BlockItem:
        next_token = self.peek()
        
        if next_token.type == TokenType.INT:
            declaration = self.parse_declaration()
            return BlockItemDeclaration(declaration=declaration)
        else:
            statement = self.parse_statement()
            return BlockItemStatement(statement=statement)
    
    def parse_postfix_or_factor(self) -> Expression:
        exp = self.parse_factor()
        next_token = self.peek()
        
        if next_token and next_token.type == TokenType.INCREMENT:
            self.advance()
            return Postfixop(operator='++', operand=exp)
        elif next_token and next_token.type == TokenType.DECREMENT:
            self.advance()
            return Postfixop(operator='--', operand=exp)
        
        return exp
    
    def parse_conditional_middle(self) -> Expression:
        self.advance()  
        true_expr = self.parse_expression(0)
        self.expect_token(TokenType.COLON)
        return true_expr

def pretty_print_ast(node, indent: int =0):
    prefix = ' ' * indent
    
    if isinstance(node, Program):
        return f"{prefix}Program:\n{pretty_print_ast(node.functions, indent + 2)}"
    elif isinstance(node, Function):
        result = f"{prefix}Function: {node.name}\n"
        result += pretty_print_ast(node.body, indent + 2)
        return result.strip()
    elif isinstance(node, Block):
        result = ""
        for item in node.items:
            result += pretty_print_ast(item, indent) + "\n"
        return result.strip()
    elif isinstance(node, Compound):
        result = f"{prefix}Compound:\n"
        result += pretty_print_ast(node.items, indent + 2)
        return result
    elif isinstance(node, BlockItemStatement):
        return f"{prefix}S:\n{pretty_print_ast(node.statement, indent + 2)}"
    elif isinstance(node, BlockItemDeclaration):
        return f"{prefix}D:\n{pretty_print_ast(node.declaration, indent + 2)}"
    elif isinstance(node, Declaration):
        if node.initializer:
            return f"{prefix}Declaration: {node.name}\n{pretty_print_ast(node.initializer, indent + 2)}"
        else:
            return f"{prefix}Declaration: {node.name} (no initializer)"
    elif isinstance(node, Return):
        return f"{prefix}Return:\n{pretty_print_ast(node.exp, indent + 2)}"
    elif isinstance(node, ExpressionStatement):
        return f"{prefix}Expression:\n{pretty_print_ast(node.exp, indent + 2)}"
    elif isinstance(node, Null):
        return f"{prefix}Null"
    elif isinstance(node, Constant):
        return f"{prefix}Constant: {node.value}"
    elif isinstance(node, Variable):
        return f"{prefix}Var: {node.name}"
    elif isinstance(node, Assignment):
        return f"{prefix}Assignment:\n{pretty_print_ast(node.left, indent + 2)}\n{pretty_print_ast(node.right, indent + 2)}"
    elif isinstance(node, UnaryExpression):
        if isinstance(node.operator, Complement):
            op_name = "Complement"
        elif isinstance(node.operator, Negate):
            op_name = "Negate"
        elif isinstance(node.operator, Exclamation):
            op_name = "LogicalNot"
        return f"{prefix}Unary ({op_name}):\n{pretty_print_ast(node.operand, indent + 2)}"
    elif isinstance(node, BinaryExpression):
        if isinstance(node.operator, Add):
            op_name = "Add"
        elif isinstance(node.operator, Subtract):
            op_name = "Subtract"
        elif isinstance(node.operator, Multiply):
            op_name = "Multiply"
        elif isinstance(node.operator, Divide):
            op_name = "Divide"
        elif isinstance(node.operator, Remainder):
            op_name = "Remainder"
        elif isinstance(node.operator, BitwiseAnd):
            op_name = "BitwiseAnd"
        elif isinstance(node.operator, BitwiseOr):
            op_name = "BitwiseOr"
        elif isinstance(node.operator, BitwiseXor):
            op_name = "BitwiseXor"
        elif isinstance(node.operator, LeftShift):
            op_name = "LeftShift"
        elif isinstance(node.operator, RightShift):
            op_name = "RightShift"
        elif isinstance(node.operator, LogicalAnd):
            op_name = "LogicalAnd"
        elif isinstance(node.operator, LogicalOr):
            op_name = "LogicalOr"
        elif isinstance(node.operator, Equal):
            op_name = "Equal"
        elif isinstance(node.operator, NotEqual):
            op_name = "NotEqual"
        elif isinstance(node.operator, LessThan):
            op_name = "LessThan"
        elif isinstance(node.operator, GreaterThan):
            op_name = "GreaterThan"
        elif isinstance(node.operator, LessOrEqual):
            op_name = "LessOrEqual"
        elif isinstance(node.operator, GreaterOrEqual):
            op_name = "GreaterOrEqual"
        else:
            op_name = "UnknownOp"
        return (f"{prefix}Binary ({op_name}):\n"
                f"{pretty_print_ast(node.left, indent + 2)}\n" 
                f"{pretty_print_ast(node.right, indent + 2)}")
    elif isinstance(node, CompoundAssignment):
        if isinstance(node.operator, Add):
            op_name = "Add"
        elif isinstance(node.operator, Subtract):
            op_name = "Subtract"
        elif isinstance(node.operator, Multiply):
            op_name = "Multiply"
        elif isinstance(node.operator, Divide):
            op_name = "Divide"
        elif isinstance(node.operator, Remainder):
            op_name = "Remainder"
        elif isinstance(node.operator, BitwiseAnd):
            op_name = "BitwiseAnd"
        elif isinstance(node.operator, BitwiseOr):
            op_name = "BitwiseOr"
        elif isinstance(node.operator, BitwiseXor):
            op_name = "BitwiseXor"
        elif isinstance(node.operator, LeftShift):
            op_name = "LeftShift"
        elif isinstance(node.operator, RightShift):
            op_name = "RightShift"
        elif isinstance(node.operator, LogicalAnd):
            op_name = "LogicalAnd"
        elif isinstance(node.operator, LogicalOr):
            op_name = "LogicalOr"
        elif isinstance(node.operator, Equal):
            op_name = "Equal"
        elif isinstance(node.operator, NotEqual):
            op_name = "NotEqual"
        elif isinstance(node.operator, LessThan):
            op_name = "LessThan"
        elif isinstance(node.operator, GreaterThan):
            op_name = "GreaterThan"
        elif isinstance(node.operator, LessOrEqual):
            op_name = "LessOrEqual"
        elif isinstance(node.operator, GreaterOrEqual):
            op_name = "GreaterOrEqual"
        else:
            op_name = "UnknownOp"
        return (f"{prefix}CompoundAssignment ({op_name}):\n"
                f"{pretty_print_ast(node.left, indent + 2)}\n"
                f"{pretty_print_ast(node.right, indent + 2)}")
    elif isinstance(node, Prefixop):
        return f"{prefix}PrefixOp ({node.operator}):\n{pretty_print_ast(node.operand, indent + 2)}"
    elif isinstance(node, Postfixop):
        return f"{prefix}PostfixOp ({node.operator}):\n{pretty_print_ast(node.operand, indent + 2)}"
    elif isinstance(node, ConditionalExpression):
        return (f"{prefix}ConditionalExpression:\n"
                f"{pretty_print_ast(node.condition, indent + 2)}\n"
                f"{pretty_print_ast(node.true_expr, indent + 2)}\n"
                f"{pretty_print_ast(node.false_expr, indent + 2)}")
    elif isinstance(node, If):
        result = f"{prefix}If:\n{pretty_print_ast(node.condition, indent + 2)}\n"
        result += f"{prefix}Then:\n{pretty_print_ast(node.then_branch, indent + 2)}\n"
        if node.else_branch:
            result += f"{prefix}Else:\n{pretty_print_ast(node.else_branch, indent + 2)}\n"
        return result.strip()
    elif isinstance(node, Break):
        return f"{prefix}Break"
    elif isinstance(node, Continue):
        return f"{prefix}Continue"
    elif isinstance(node, While):
        result = f"{prefix}While:\n{pretty_print_ast(node.condition, indent + 2)}\n"
        result += f"{prefix}Body:\n{pretty_print_ast(node.body, indent + 2)}"
        return result
    elif isinstance(node, DoWhile):
        result = f"{prefix}DoWhile:\n"
        result += f"{prefix}Body:\n{pretty_print_ast(node.body, indent + 2)}\n"
        result += f"{prefix}Condition:\n{pretty_print_ast(node.condition, indent + 2)}"
        return result
    elif isinstance(node, InitDecl):
        return f"{prefix}InitDecl:\n{pretty_print_ast(node.declaration, indent + 2)}"
    elif isinstance(node, InitExp):
        if node.exp:
            return f"{prefix}InitExp:\n{pretty_print_ast(node.exp, indent + 2)}"
        else:
            return f"{prefix}InitExp: (empty)"
    elif isinstance(node, For):
        result = f"{prefix}For:\n"
        result += f"{prefix}Init:\n{pretty_print_ast(node.init, indent + 2)}\n"
        if node.condition:
            result += f"{prefix}Condition:\n{pretty_print_ast(node.condition, indent + 2)}\n"
        if node.post:
            result += f"{prefix}Post:\n{pretty_print_ast(node.post, indent + 2)}\n"
        result += f"{prefix}Body:\n{pretty_print_ast(node.body, indent + 2)}"
        return result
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