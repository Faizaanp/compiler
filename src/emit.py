"""
This module writes assembly code to a file.
"""

import platform
import codegen

def emit_operand(operand) -> str:
    if isinstance(operand, codegen.Imm):
        return f"${operand.value}"
    elif isinstance(operand, codegen.Register):
        if operand.name == "eax":
            return "%eax"
        elif operand.name == "r10d":
            return "%r10d"
        else:
            return f"%{operand.name}"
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
        else:
            raise Exception(f"Unknown unary operator: {instruction.operator}")
    elif isinstance(instruction, codegen.AllocateStack):
        return f"    subq ${instruction.size}, %rsp"
    elif isinstance(instruction, codegen.Ret):
        return "    movq %rbp, %rsp\n    popq %rbp\n    ret"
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
    line = []
    line.append(emit_function(program.functions))
    return "\n".join(line)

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
    
