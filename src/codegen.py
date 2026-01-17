"""
This module converts an AST into assembly code.
"""

import typing 
from dataclasses import dataclass
from lexer import TokenType
from parser import program, Function, Return, Constant

@dataclass
class Imm:
    value: int

@dataclass
class Register:
    name: str = "eax"

Operand = typing.Union[Imm, Register]

@dataclass
class Mov:
    dest: Operand
    src: Operand

@dataclass
class Ret:
    pass

instruction = typing.Union[Mov, Ret]

@dataclass 
class AsmFunction:
    name: str
    instructions: typing.List[instruction]

@dataclass
class AsmProgram:
    functions: AsmFunction

def generate_constant(const_node: Constant) -> Operand:
    return Imm(value=const_node.value)

def generate_return(ret_node: Return) -> typing.List[instruction]:
    exp_operand = generate_constant(ret_node.exp)
    return [
        Mov(dest=Register(name="eax"), src=exp_operand),
        Ret()
    ]

def generate_function(func_node: Function) -> AsmFunction:
    instructions = generate_return(func_node.body)
    return AsmFunction(name=func_node.name, instructions=instructions)

def generate_program(prog_node: program) -> AsmProgram:
    asm_function = generate_function(prog_node.functions)
    return AsmProgram(functions=asm_function)

def generate_assembly(ast):
    """
    Args:
        ast: Abstract syntax tree from the parser
        
    Returns:
        Assembly code representation
        
    Raises:
        Exception: If code generation fails
    """
    #rtodo
    asm_program = generate_program(ast)
    return asm_program
