"""
This module converts an AST into assembly code.
"""

import typing 
from dataclasses import dataclass
from lexer import TokenType
from parser import Program, Function, Return, Constant
import tacky

@dataclass
class Imm:
    value: int

@dataclass
class Register:
    name: str 

@dataclass
class PseudoRegister:
    identifier: str

@dataclass 
class StackLocation:
    offset: int

Operand = typing.Union[Imm, Register, PseudoRegister, StackLocation]

@dataclass
class Mov:
    dest: Operand
    src: Operand

@dataclass
class Neg:
    pass

@dataclass
class Not:
    pass

@dataclass
class LogicalNot:
    pass

UnaryOp= typing.Union[Neg, Not, LogicalNot]

@dataclass
class Unary:
    operator: UnaryOp
    operand: Operand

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
    Add, Subtract, Multiply,
    BitwiseAnd, BitwiseOr, BitwiseXor,
    LeftShift, RightShift,
    LogicalAnd, LogicalOr, 
    Equal, NotEqual,
    LessThan, LessOrEqual,
    GreaterThan, GreaterOrEqual
]

@dataclass
class Binary:
    operator: BinaryOp
    src: Operand
    dest: Operand

@dataclass
class Idiv:
    divisor: Operand

@dataclass
class Cdq:
    pass

@dataclass
class AllocateStack:
    size: int

@dataclass
class Ret:
    pass

@dataclass
class Cmp:
    left: Operand
    right: Operand
    operator: str 
    dest: Operand

@dataclass
class Jump:
    label: str

@dataclass
class JumpIfZero:
    label: str

@dataclass
class JumpIfNotZero:
    label: str

@dataclass
class Goto:
    label: str

@dataclass
class AsmLabel:
    name: str

@dataclass
class Test:
    operand: Operand

instruction = typing.Union[
    Mov, Ret, Unary, AllocateStack, 
    Binary, Idiv, Cdq, Cmp, Jump, JumpIfZero, 
    JumpIfNotZero, Goto, AsmLabel, Test
]

@dataclass 
class AsmFunction:
    name: str
    instructions: typing.List[instruction]

@dataclass
class AsmProgram:
    functions: AsmFunction

def convert_tacky_operand(tacky_operand: tacky.Val) -> Operand:
    if isinstance(tacky_operand, tacky.Constant):
        return Imm(value=tacky_operand.value)
    elif isinstance(tacky_operand, tacky.Variable):
        return PseudoRegister(identifier=tacky_operand.name)
    else:
        raise Exception(f"Unknown tacky operand type: {tacky_operand}")

def convert_tacky_unary_op(tacky_op: tacky.UnaryOp) -> UnaryOp:
    if isinstance(tacky_op, tacky.Negate):
        return Neg()
    elif isinstance(tacky_op, tacky.Complement):
        return Not()
    elif isinstance(tacky_op, tacky.Exclamation):
        return LogicalNot()
    else:
        raise Exception(f"Unknown tacky unary operator: {tacky_op}")
    
def convert_tacky_binary_op(tacky_op: tacky.BinaryOp) -> BinaryOp:
    if isinstance(tacky_op, tacky.Add):
        return Add()
    elif isinstance(tacky_op, tacky.Subtract):
        return Subtract()
    elif isinstance(tacky_op, tacky.Multiply):
        return Multiply()
    elif isinstance(tacky_op, tacky.BitwiseAnd):
        return BitwiseAnd()
    elif isinstance(tacky_op, tacky.BitwiseOr):
        return BitwiseOr()
    elif isinstance(tacky_op, tacky.BitwiseXor):
        return BitwiseXor()
    elif isinstance(tacky_op, tacky.LeftShift):
        return LeftShift()
    elif isinstance(tacky_op, tacky.RightShift):
        return RightShift()
    elif isinstance(tacky_op, tacky.LogicalAnd):
        return LogicalAnd()
    elif isinstance(tacky_op, tacky.LogicalOr):
        return LogicalOr()
    elif isinstance(tacky_op, tacky.Equal):
        return Equal()
    elif isinstance(tacky_op, tacky.NotEqual):
        return NotEqual()
    elif isinstance(tacky_op, tacky.LessThan):
        return LessThan()
    elif isinstance(tacky_op, tacky.LessOrEqual):
        return LessOrEqual()
    elif isinstance(tacky_op, tacky.GreaterThan):
        return GreaterThan()
    elif isinstance(tacky_op, tacky.GreaterOrEqual):
        return GreaterOrEqual()
    else:
        raise Exception(f"Unknown tacky binary operator: {tacky_op}")
    
def convert_tacky_statement(statement: tacky.Statement) -> typing.List[instruction]:
    if isinstance(statement, tacky.Return):
        exp_operand = convert_tacky_operand(statement.exp)
        return [
            Mov(dest=Register(name="eax"), src=exp_operand),
            Ret()
        ]
    elif isinstance(statement, tacky.UnaryOperation):
        src_operand = convert_tacky_operand(statement.src)
        dest_operand = convert_tacky_operand(statement.dest)
        unary_op = convert_tacky_unary_op(statement.operator)
        return [
            Mov(dest=dest_operand, src=src_operand),
            Unary(operator=unary_op, operand=dest_operand)
        ]
    elif isinstance(statement, tacky.BinaryOperation):
        left_operand = convert_tacky_operand(statement.left)
        right_operand = convert_tacky_operand(statement.right)
        dest_operand = convert_tacky_operand(statement.dest)

        if isinstance(statement.operator, tacky.Divide):
            return [
                Mov(dest=Register(name="eax"), src=left_operand),
                Cdq(),
                Idiv(divisor=right_operand),
                Mov(dest=dest_operand, src=Register(name="eax"))
            ]
        elif isinstance(statement.operator, tacky.Remainder):
            return [
                Mov(dest=Register(name="eax"), src=left_operand),
                Cdq(),
                Idiv(divisor=right_operand),
                Mov(dest=dest_operand, src=Register(name="edx"))
            ]
        elif isinstance(statement.operator, (
            tacky.Equal, tacky.NotEqual, 
            tacky.LessThan, tacky.LessOrEqual, 
            tacky.GreaterThan, tacky.GreaterOrEqual
            )):
            cmp_operator = ""
            if isinstance(statement.operator, tacky.Equal):
                cmp_operator = "e"
            elif isinstance(statement.operator, tacky.NotEqual):
                cmp_operator = "ne"
            elif isinstance(statement.operator, tacky.LessThan):
                cmp_operator = "l"
            elif isinstance(statement.operator, tacky.LessOrEqual):
                cmp_operator = "le"
            elif isinstance(statement.operator, tacky.GreaterThan):
                cmp_operator = "g"
            elif isinstance(statement.operator, tacky.GreaterOrEqual):
                cmp_operator = "ge"
            return [
                Mov(dest=Register(name="eax"), src=left_operand),
                Cmp(left=Register(name="eax"), right=right_operand, operator=cmp_operator, dest=dest_operand),
            ]
        else:
            binary_op = convert_tacky_binary_op(statement.operator)
            return [
                Mov(dest=dest_operand, src=left_operand),
                Binary(operator=binary_op, src=right_operand, dest=dest_operand)
            ]
    elif isinstance(statement, tacky.Label):
        return [AsmLabel(name=statement.name)]
    elif isinstance(statement, tacky.Goto):
        return [Goto(label=statement.label)]
    elif isinstance(statement, tacky.Jump):
        if statement.condition == 'jmp':
            return [Jump(label=statement.label)]

        src_operand = convert_tacky_operand(statement.src) if statement.src is not None else None
        test_instrs = []
        if src_operand is not None:
            # Move to eax then test eax, eax
            test_instrs.append(Mov(dest=Register(name="eax"), src=src_operand))
            test_instrs.append(Test(operand=Register(name="eax")))

        if statement.condition == 'jz':
            return test_instrs + [JumpIfZero(label=statement.label)]
        elif statement.condition == 'jnz':
            return test_instrs + [JumpIfNotZero(label=statement.label)]
    else:
        raise Exception(f"Unknown tacky statement type: {statement}")
    
def convert_tacky_function(func_node: tacky.Function) -> AsmFunction:
    asm_instructions = []
    for stmt in func_node.body:
        asm_instructions.extend(convert_tacky_statement(stmt))
    return AsmFunction(name=func_node.name, instructions=asm_instructions)

def convert_tacky_program(prog_node: tacky.Program) -> AsmProgram:
    asm_function = convert_tacky_function(prog_node.functions[0])
    return AsmProgram(functions=asm_function)

def replace_pseudo_registers(asm_program: AsmProgram) -> typing.Tuple[AsmProgram, int]:
    offset_map: typing.Dict[str, int] = {}
    current_offset = 0

    def replace_operand(operand: Operand) -> Operand:
        nonlocal current_offset
        if isinstance(operand, PseudoRegister):
            if operand.identifier not in offset_map:
                current_offset -= 4
                offset_map[operand.identifier] = current_offset
            return StackLocation(offset=offset_map[operand.identifier])
        return operand
    
    def replace_in_instruction(instr: instruction) -> instruction:
        if isinstance(instr, Mov):
            new_dest = replace_operand(instr.dest)
            new_src = replace_operand(instr.src)
            return Mov(dest=new_dest, src=new_src)
        elif isinstance(instr, Unary):
            new_operand = replace_operand(instr.operand)
            return Unary(operator=instr.operator, operand=new_operand)
        elif isinstance(instr, Binary):
            new_src = replace_operand(instr.src)
            new_dest = replace_operand(instr.dest)
            return Binary(operator=instr.operator, src=new_src, dest=new_dest)
        elif isinstance(instr, Idiv):
            new_divisor = replace_operand(instr.divisor)
            return Idiv(divisor=new_divisor)
        elif isinstance(instr, Cmp):
            new_left = replace_operand(instr.left)
            new_right = replace_operand(instr.right)
            new_dest = replace_operand(instr.dest)
            return Cmp(left=new_left, right=new_right, operator=instr.operator, dest=new_dest)
        elif isinstance(instr, Test):
            new_operand = replace_operand(instr.operand)
            return Test(operand=new_operand)
        else:
            return instr
    
    new_instructions = []
    for instr in asm_program.functions.instructions:
        new_instructions.append(replace_in_instruction(instr))
    
    new_function = AsmFunction(name=asm_program.functions.name, instructions=new_instructions)
    new_program = AsmProgram(functions=new_function)

    stack_size = -current_offset if current_offset < 0 else 0
    
    return new_program, stack_size

def fix_instructions(program: AsmProgram, stack_size: int) -> AsmProgram:
    new_instructions = []
    
    if stack_size > 0:
        new_instructions.append(AllocateStack(size=stack_size))
    
    for instr in program.functions.instructions:
        if isinstance(instr, Mov) and isinstance(instr.src, StackLocation) and isinstance(instr.dest, StackLocation):
            new_instructions.append(Mov(dest=Register(name="r10d"), src=instr.src))
            new_instructions.append(Mov(dest=instr.dest, src=Register(name="r10d")))
        elif isinstance(instr, Binary):
            if isinstance(instr.operator, Multiply):
                if isinstance(instr.dest, StackLocation):
                    new_instructions.append(Mov(dest=Register(name="r11d"), src=instr.dest))
                    new_instructions.append(Binary(operator=instr.operator, src=instr.src, dest=Register(name="r11d")))
                    new_instructions.append(Mov(dest=instr.dest, src=Register(name="r11d")))
                else:
                    new_instructions.append(instr)
            else:
                if isinstance(instr.src, StackLocation) and isinstance(instr.dest, StackLocation):
                    new_instructions.append(Mov(dest=Register(name="r10d"), src=instr.src))
                    new_instructions.append(Binary(operator=instr.operator, src=Register(name="r10d"), dest=instr.dest))
                else:
                    new_instructions.append(instr)
        elif isinstance(instr, Idiv):
            if isinstance(instr.divisor, Imm):
                new_instructions.append(Mov(dest=Register(name="r10d"), src=instr.divisor))
                new_instructions.append(Idiv(divisor=Register(name="r10d")))
            else:
                new_instructions.append(instr)
        elif isinstance(instr, Cmp):
            if isinstance(instr.left, StackLocation) and isinstance(instr.right, StackLocation):
                new_instructions.append(Mov(dest=Register(name="r10d"), src=instr.right))
                new_instructions.append(Cmp(left=instr.left, right=Register(name="r10d"), operator=instr.operator, dest=instr.dest))
            elif isinstance(instr.right, Imm) and isinstance(instr.left, StackLocation):
                new_instructions.append(Mov(dest=Register(name="r10d"), src=instr.right))
                new_instructions.append(Cmp(left=instr.left, right=Register(name="r10d"), operator=instr.operator, dest=instr.dest))
            else:
                new_instructions.append(instr)
        elif isinstance(instr, Test):
            if isinstance(instr.operand, StackLocation):
                new_instructions.append(Mov(dest=Register(name="r10d"), src=instr.operand))
                new_instructions.append(Test(operand=Register(name="r10d")))
            else:
                new_instructions.append(instr)
        else:
            new_instructions.append(instr)
    
    new_function = AsmFunction(name=program.functions.name, instructions=new_instructions)
    return AsmProgram(functions=new_function)

#old code, from ast to assembly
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

def generate_program(prog_node: Program) -> AsmProgram:
    asm_function = generate_function(prog_node.functions)
    return AsmProgram(functions=asm_function)

def generate_assembly(tacky_program: tacky.Program) -> AsmProgram:
    """
    Args:
        tacky_program: TACKY intermediate representation
        
    Returns:
        Assembly code representation
        
    Raises:
        Exception: If code generation fails
    """
    asm_program = convert_tacky_program(tacky_program)
    asm_program, stack_size = replace_pseudo_registers(asm_program)
    asm_program = fix_instructions(asm_program, stack_size)
    return asm_program
