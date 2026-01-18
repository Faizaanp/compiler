"""
This module Converts C AST to three-address code
"""

from dataclasses import dataclass
import typing
import parser

temp_var_counter = 0

def make_new_temp_var() -> str:
    global temp_var_counter
    name = f"t{temp_var_counter}"
    temp_var_counter += 1
    return name

@dataclass
class Constant:
    value: int

@dataclass
class Variable:
    name: str

Val = typing.Union[Constant, Variable]

@dataclass
class Negate:
    pass

@dataclass
class Complement:
    pass

UnaryOp = typing.Union[Negate, Complement]

@dataclass
class Return:
    exp: Val

@dataclass
class UnaryOperation:
    operator: UnaryOp
    src: Val
    dest: Val

Statement = typing.Union[Return, UnaryOperation]

@dataclass
class Function:
    name: str
    body: typing.List[Statement]

@dataclass
class Program:
    functions: typing.List[Function]

def emit_tacky_exp(exp, statements: typing.List[Statement]) -> Val:
    
    from parser import Constant as ASTConstant, UnaryExpression as ASTUnary
    from parser import Complement as ParserComplement, Negate as ParserNegate
    
    if isinstance(exp, ASTConstant):
        return Constant(value=exp.value)
    
    elif isinstance(exp, ASTUnary):
        src = emit_tacky_exp(exp.operand, statements)
        dst_name = make_new_temp_var()
        dst = Variable(name=dst_name)
        
        if isinstance(exp.operator, ParserComplement):
            tacky_op = Complement()
        elif isinstance(exp.operator, ParserNegate):
            tacky_op = Negate()
        else:
            raise ValueError(f"Unknown operator: {exp.operator}")
        
        statements.append(UnaryOperation(operator=tacky_op, src=src, dest=dst))
        return dst
    
    else:
        raise ValueError(f"Unknown expression type: {type(exp)}")
    
def emit_tacky_return(ret_node, statements: typing.List[Statement]):
    ret_exp = emit_tacky_exp(ret_node.exp, statements)
    statements.append(Return(exp=ret_exp))

def emit_tacky_function(func_node) -> Function:
    statements: typing.List[Statement] = []
    emit_tacky_return(func_node.body, statements)
    return Function(name=func_node.name, body=statements)

def emit_tacky_program(prog_node) -> Program:
    tacky_func = emit_tacky_function(prog_node.functions)
    return Program(functions=[tacky_func])

def pretty_print_tacky_ast(node, indent=0) -> str:
    prefix = ' ' * indent
    if isinstance(node, Program):
        result = f"{prefix}Program:\n"
        result += pretty_print_tacky_ast(node.functions[0], indent + 2)
        return result
    elif isinstance(node, Function):
        result = f"{prefix}Function: {node.name}\n"
        for stmt in node.body:
            result += pretty_print_tacky_ast(stmt, indent + 2) + "\n"
        return result.strip()
    elif isinstance(node, Return):
        return f"{prefix}Return: {pretty_print_tacky_ast(node.exp, indent + 2)}"
    elif isinstance(node, UnaryOperation):
        op_name = "Complement" if isinstance(node.operator, Complement) else "Negate"
        return (f"{prefix}UnaryOperation ({op_name}):\n"
                f"{pretty_print_tacky_ast(node.src, indent + 2)} -> "
                f"{pretty_print_tacky_ast(node.dest, indent + 2)}")
    elif isinstance(node, Constant):
        return f"{prefix}Constant: {node.value}"
    elif isinstance(node, Variable):
        return f"{prefix}Variable: {node.name}"
    return f"{prefix}{node}"

def emit_tacky(ast):
    """
    Args:
        ast: Abstract syntax tree from the parser

    Returns:
        Tacky representation of the program
    """
    return emit_tacky_program(ast)