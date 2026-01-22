"""
This module writes assembly code to a file.
"""

import platform
import codegen

def emit_operand(operand) -> str:
    if isinstance(operand, codegen.Imm):
        return f"${operand.value}"
    elif isinstance(operand, codegen.Register):
        register_map = {
            "eax": "%eax",
            "edx": "%edx",
            "r10d": "%r10d",
            "r11d": "%r11d"
        }
        if operand.name in register_map:
            return register_map[operand.name]
        else:
            raise Exception(f"Unknown register: {operand.name}")
    elif isinstance(operand, codegen.StackLocation):
        return f"{operand.offset}(%rbp)"
    else:
        raise Exception(f"Unknown operand type: {operand}")

def emit_instruction(instruction: codegen.instruction) -> str:
    if isinstance(instruction, codegen.Mov):
        dest = emit_operand(instruction.dest)
        src = emit_operand(instruction.src)
        return f"    movl {src}, {dest}"
    elif isinstance(instruction, codegen.Unary):
        operand = emit_operand(instruction.operand)
        if isinstance(instruction.operator, codegen.Neg):
            return f"    negl {operand}"
        elif isinstance(instruction.operator, codegen.Not):
            return f"    notl {operand}"
        elif isinstance(instruction.operator, codegen.LogicalNot):
            # Load operand into eax, test, setz into al, movzbl to zero extend into destination
            return f"    movl {operand}, %eax\n    testl %eax, %eax\n    setz %al\n    movzbl %al, %eax\n    movl %eax, {operand}"
        else:
            raise Exception(f"Unknown unary operator: {instruction.operator}")
    elif isinstance(instruction, codegen.Binary):
        dest = emit_operand(instruction.dest)
        src = emit_operand(instruction.src)
        if isinstance(instruction.operator, codegen.Add):
            return f"    addl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.Subtract):
            return f"    subl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.Multiply):
            return f"    imull {src}, {dest}"
        elif isinstance(instruction.operator, codegen.BitwiseAnd):
            return f"    andl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.BitwiseOr):
            return f"    orl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.BitwiseXor):
            return f"    xorl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.LeftShift):
            return f"    sall {src}, {dest}"
        elif isinstance(instruction.operator, codegen.RightShift):
            return f"    sarl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.LogicalAnd):
            return f"    andl {src}, {dest}"
        elif isinstance(instruction.operator, codegen.LogicalOr):
            return f"    orl {src}, {dest}"
        else:
            raise Exception(f"Unknown binary operator: {instruction.operator}")
    elif isinstance(instruction, codegen.Idiv):
        divisor = emit_operand(instruction.divisor)
        return f"    idivl {divisor}"
    elif isinstance(instruction, codegen.Cdq):
        return "    cdq"
    elif isinstance(instruction, codegen.AllocateStack):
        return f"    subq ${instruction.size}, %rsp"
    elif isinstance(instruction, codegen.Ret):
        return "    movq %rbp, %rsp\n    popq %rbp\n    ret"
    elif isinstance(instruction, codegen.Cmp):
        left = emit_operand(instruction.left)
        right = emit_operand(instruction.right)
        lines = []
        lines.append(f"    cmpl {right}, {left}")
        set_instr_map = {
            "e": "setz",
            "ne": "setne",
            "l": "setl",
            "le": "setle",
            "g": "setg",
            "ge": "setge"
        }
        if instruction.operator in set_instr_map:
            set_instr = set_instr_map[instruction.operator]
            lines.append(f"    {set_instr} %al")
            lines.append(f"    movzbl %al, %eax")
            dest = emit_operand(instruction.dest)
            lines.append(f"    movl %eax, {dest}")
            return "\n".join(lines)
        else:
            raise Exception(f"Unknown comparison operator: {instruction.operator}")
    elif isinstance(instruction, codegen.AsmLabel):
        return f"{instruction.name}:"
    elif isinstance(instruction, codegen.Jump):
        return f"    jmp {instruction.label}"
    elif isinstance(instruction, codegen.Goto):
        return f"    jmp {instruction.label}"
    elif isinstance(instruction, codegen.JumpIfZero):
        return f"    jz {instruction.label}"
    elif isinstance(instruction, codegen.JumpIfNotZero):
        return f"    jnz {instruction.label}"
    elif isinstance(instruction, codegen.Test):
        operand = emit_operand(instruction.operand)
        return f"    testl {operand}, {operand}"
    else:
        raise Exception(f"Unknown instruction type: {instruction}")
    
def emit_function(function: codegen.AsmFunction) -> str:
    system = platform.system()

    func_header = f".globl {function.name}\n{function.name}:"
    prologue = "    pushq %rbp\n    movq %rsp, %rbp"
    
    lines = []
    lines.append(func_header)
    lines.append(prologue)
    for instr in function.instructions:
        lines.append(emit_instruction(instr))
    return "\n".join(lines)

def emit_program(program: codegen.AsmProgram) -> str:
    lines = []
    lines.append(emit_function(program.functions))
    return "\n".join(lines)

def emit(assembly, output_file):
    """    
    Args:
        assembly: Assembly code representation from code generation
        output_file: Path to the output assembly file
        
    Raises:
        Exception: If emission fails
    """
    # to do
    asm_code = emit_program(assembly)
    with open(output_file, 'w') as f:
        f.write(asm_code)
        f.write('\n')