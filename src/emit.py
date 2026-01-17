"""
This module writes assembly code to a file.
"""

import platform
import codegen

def emit_operand(operand) -> str:
    if isinstance(operand, codegen.Imm):
        return f"${operand.value}"
    elif isinstance(operand, codegen.Register):
        return f"%{operand.name}"
    else:
        raise Exception(f"Unknown operand type: {operand}")

def emit_instruction(instruction: codegen.instruction) -> str:
    if isinstance(instruction, codegen.Mov):
        dest = emit_operand(instruction.dest)
        src = emit_operand(instruction.src)
        return f"    movl {src}, {dest}"
    elif isinstance(instruction, codegen.Ret):
        return "    ret"
    else:
        raise Exception(f"Unknown instruction type: {instruction}")
    
def emit_function(function: codegen.AsmFunction) -> str:
    system = platform.system()

    func_header = f".globl {function.name}\n{function.name}:"
    
    lines = []
    lines.append(func_header)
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
    
