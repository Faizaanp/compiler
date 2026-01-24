#!/usr/bin/env python3
import sys
import os
import subprocess
import argparse
from pathlib import Path

from lexer import lex
from parser import parse
from codegen import generate_assembly
from emit import emit
from tacky import emit_tacky


def preprocess(source_file, preprocessed_file):
    """Run GCC preprocessor on the source file."""
    cmd = ["gcc", "-E", "-P", source_file, "-o", preprocessed_file]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Preprocessing failed: {result.stderr}", file=sys.stderr)
        return False
    return True


def assemble_and_link(assembly_file, output_file):
    """Assemble and link the assembly file to produce an executable."""
    cmd = ["gcc", assembly_file, "-o", output_file]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Assembly/linking failed: {result.stderr}", file=sys.stderr)
        return False
    return True

def run_lexer(preprocessed_code):
    try:
        with open(preprocessed_code, 'r') as f:
            code = f.read()
        tokens = lex(code)
        return tokens
    except Exception as e:
        print(f"Lexing failed: {e}", file=sys.stderr)
        return None
    

def main():
    parser = argparse.ArgumentParser(description="C Compiler Driver")
    parser.add_argument("source_file", help="Path to the C source file")
    parser.add_argument("--lex", action="store_true", help="Run lexer only")
    parser.add_argument("--parse", action="store_true", help="Run lexer and parser only")
    parser.add_argument("--validate", action="store_true", help="Run through semantic analysis only")
    parser.add_argument("--codegen", action="store_true", help="Run through code generation only")
    parser.add_argument("-S", action="store_true", help="Emit assembly file but don't assemble/link")
    parser.add_argument("--debug", action="store_true", help="Enable debug output")
    parser.add_argument("--tacky", action="store_true", help="Emit Tacky intermediate representation")

    args = parser.parse_args()
    
    source_file = args.source_file
    
    if not os.path.exists(source_file):
        print(f"Error: Source file '{source_file}' not found", file=sys.stderr)
        return 1
    
    # Get file paths
    source_path = Path(source_file)
    base_name = source_path.stem
    directory = source_path.parent
    
    preprocessed_file = directory / f"{base_name}.i"
    assembly_file = directory / f"{base_name}.s"
    output_file = directory / base_name
    
    try:
        # Step 1: Preprocess
        if not preprocess(source_file, str(preprocessed_file)):
            return 1
        
        # Read preprocessed file
        with open(preprocessed_file, 'r') as f:
            preprocessed_code = f.read()
        
        # Step 2: Lex
        try:
            tokens = lex(preprocessed_code)
        except Exception as e:
            print(f"Lexing failed: {e}", file=sys.stderr)
            preprocessed_file.unlink(missing_ok=True)
            return 1
        
        if args.lex:
            if args.debug:
                for t in tokens:
                    print(t)
            preprocessed_file.unlink(missing_ok=True)
            return 0
        
        # Step 3: Parse
        try:
            ast = parse(tokens)
        except Exception as e:
            print(f"Parsing failed: {e}", file=sys.stderr)
            preprocessed_file.unlink(missing_ok=True)
            return 1
        
        if args.parse:
            if args.debug:
                from parser import pretty_print_ast
                print(pretty_print_ast(ast))
            preprocessed_file.unlink(missing_ok=True)
            return 0
        
        if args.validate:
            try:
                from semantics.variable_resolution import validate_ast
                from semantics.label_resolutuon import resolve_labels_in_program

                try:
                    validated_ast = validate_ast(ast)
                except Exception as e:
                    print(f"Variable resolution failed: {e}", file=sys.stderr)
                    preprocessed_file.unlink(missing_ok=True)
                    return 1
                try:
                    validated_ast = resolve_labels_in_program(validated_ast)
                except Exception as e:
                    print(f"Label resolution failed: {e}", file=sys.stderr)
                    preprocessed_file.unlink(missing_ok=True)
                    return 1
                if args.debug:
                    from parser import pretty_print_ast
                    print(pretty_print_ast(validated_ast))
                preprocessed_file.unlink(missing_ok=True)
                return 0
            except Exception as e:
                print(f"Semantic analysis failed: {e}", file=sys.stderr)
                preprocessed_file.unlink(missing_ok=True)
                return 1
        
        if args.tacky:
            try:
                from semantics.variable_resolution import validate_ast
                from semantics.label_resolutuon import resolve_labels_in_program
                from semantics.loop_labeling import label_loops
        
                validated_ast = validate_ast(ast)
                validated_ast = resolve_labels_in_program(validated_ast)
                validated_ast = label_loops(validated_ast)
                tacky_ast = emit_tacky(validated_ast)
                if args.debug:
                    from tacky import pretty_print_tacky_ast
                    print(pretty_print_tacky_ast(tacky_ast))
                preprocessed_file.unlink(missing_ok=True)
                return 0
            except Exception as e:
                print(f"Tacky emission failed: {e}", file=sys.stderr)
                preprocessed_file.unlink(missing_ok=True)
                return 1
        
        # Step 4: Generate assembly
        try:
            from semantics.variable_resolution import validate_ast
            from semantics.label_resolutuon import resolve_labels_in_program
            from semantics.loop_labeling import label_loops
            validated_ast = validate_ast(ast)
            validated_ast = resolve_labels_in_program(validated_ast)
            validated_ast = label_loops(validated_ast)
            tacky_program = emit_tacky(validated_ast)
            assembly = generate_assembly(tacky_program)
        except Exception as e:
            print(f"Code generation failed: {e}", file=sys.stderr)
            preprocessed_file.unlink(missing_ok=True)
            return 1
        
        if args.codegen:
            if args.debug:
                print(assembly)
            preprocessed_file.unlink(missing_ok=True)
            return 0
        
        # Step 5: Emit assembly
        try:
            emit(assembly, str(assembly_file))
        except Exception as e:
            print(f"Code emission failed: {e}", file=sys.stderr)
            preprocessed_file.unlink(missing_ok=True)
            return 1
        
        # Clean up preprocessed file
        preprocessed_file.unlink(missing_ok=True)
        
        if args.S:
            # Stop after emitting assembly file
            return 0
        
        # Step 6: Assemble and link
        if not assemble_and_link(str(assembly_file), str(output_file)):
            assembly_file.unlink(missing_ok=True)
            return 1
        
        # Clean up assembly file
        assembly_file.unlink(missing_ok=True)
        
        return 0
        
    except Exception as e:
        print(f"Compilation failed: {e}", file=sys.stderr)
        # Clean up any intermediate files
        preprocessed_file.unlink(missing_ok=True)
        assembly_file.unlink(missing_ok=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
