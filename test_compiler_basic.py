#!/usr/bin/env python3
"""
Basic test runner for the C compiler.
Tests the compiler against known working examples and validates outputs.
"""

import subprocess
import sys
import os
from pathlib import Path
import json

class CompilerTester:
    def __init__(self, compiler_path, examples_dir):
        self.compiler = Path(compiler_path)
        self.examples_dir = Path(examples_dir)
        self.passed = 0
        self.failed = 0
        self.errors = []
        self.skipped = []
        
        # Invalid files that should NOT compile (intentional error examples)
        self.invalid_files = {
            "duplicate_var.c",
            "goto_duplicate_label.c", 
            "goto_undefined_label.c",
            "test_duplicate_var.c",
            "test_switch_error_case_outside.c",
            "test_switch_error_duplicate_default.c",
            "undeclared_var.c"
        }
        
        # Test cases: (source_file, expected_exit_code, description)
        # Basic functionality
        self.test_cases = [
            # --- Basic Returns ---
            ("valid_return_0.c", 0, "Return 0"),
            ("valid_return_2.c", 2, "Return 2"),
            
            # --- Unary Operators ---
            ("unary_negate.c", 254, "Unary negation (-2)"),
            ("unary_complement.c", 250, "Bitwise complement (~5)"),
            ("unary_nested.c", 3, "Nested unary operators"),
            ("logical_not_test.c", 0, "Logical NOT operator"),
            
            # --- Binary Arithmetic Operators ---
            ("binary_test.c", 5, "Binary addition (2 + 3)"),
            ("division_remainder_test.c", 2, "Division and modulo"),
            
            # --- Comparison Operators ---
            ("equal_test.c", 1, "Equality comparison"),
            ("not_equal_test.c", 1, "Inequality comparison"),
            ("less_than_test.c", 1, "Less than comparison"),
            ("greater_than_test.c", 1, "Greater than comparison"),
            
            # --- Logical Operators ---
            ("logical_test.c", 0, "Logical operations"),
            
            # --- Bitwise Operators ---
            ("bitwise_op.c", 3, "Multiple bitwise ops"),
            
            # --- Operator Precedence & Associativity ---
            ("parentheses_test.c", 9, "Parentheses override precedence"),
            ("precedence_test1.c", 7, "Operator precedence"),
            ("associativity_test.c", 0, "Operator associativity"),
            ("unary_binary_test.c", 1, "Mixed unary and binary"),
            ("all_operators_test.c", 1, "All operators combined"),
            
            # --- Variables & Assignment ---
            ("var_test.c", 8, "Variable declaration and assignment"),
            ("assign.c", 5, "Assignment operators"),
            ("compound_assign.c", 8, "Compound assignment"),
            ("vars_multi_ops.c", 6, "Multiple variables and operations"),
            
            # --- Control Flow ---
            ("simple_if.c", 42, "Simple if statement"),
            ("nested_if.c", 1, "Nested if statements"),
            ("if_else_if.c", 5, "If-else-if chain"),
            ("conditional_expr.c", 10, "Ternary conditional"),
            ("nested_conditional.c", 100, "Nested conditionals"),
            ("test_compound.c", 3, "Compound statements"),
            
            # --- Loops ---
            ("test_while_sum.c", 9, "While with break/continue"),
            ("test_dowhile_sum.c", 9, "Do-while with break/continue"),
            ("test_for_sum.c", 9, "For with break/continue"),
            ("test_nested_loops.c", 15, "Nested loops"),
            
            # --- Switch Statements ---
            ("test_switch_simple.c", 20, "Simple switch"),
            ("test_switch_fallthrough.c", 110, "Switch fallthrough"),
            ("test_switch_nested_if.c", 42, "Switch with nested if"),
            ("test_switch_in_loop.c", 63, "Switch inside loop (2111 % 256)"),
            ("test_switch_nested.c", 12, "Nested switches"),
            
            # --- Goto ---
            ("goto_loop.c", 5, "Goto loop"),
            ("goto_multiple_labels.c", 2, "Multiple goto labels"),
            
            # --- Increment/Decrement ---
            ("prefix_inc.c", 6, "Prefix increment"),
            ("postfix_inc.c", 5, "Postfix increment"),
        ]
    
    def compile_and_run(self, source_file):
        """Compile a source file and return the compiled executable path and success status."""
        # Skip known invalid files
        if source_file in self.invalid_files:
            return None, False, f"Skipping invalid example file"
        
        source_path = self.examples_dir / source_file
        
        if not source_path.exists():
            return None, False, f"Source file not found: {source_file}"
        
        # Get output file path (add .exe on Windows)
        base_name = source_path.stem
        exe_name = base_name + (".exe" if sys.platform == "win32" else "")
        output_file = self.examples_dir / exe_name
        
        # Run compiler
        try:
            result = subprocess.run(
                [sys.executable, str(self.compiler), str(source_path)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return None, False, f"Compilation failed: {result.stderr}"
            
            if not output_file.exists():
                return None, False, "Executable not created"
            
            return output_file, True, "Compiled successfully"
            
        except subprocess.TimeoutExpired:
            return None, False, "Compilation timeout"
        except Exception as e:
            return None, False, f"Compilation error: {str(e)}"
    
    def run_executable(self, executable_path):
        """Run compiled executable and return exit code."""
        try:
            result = subprocess.run(
                [str(executable_path)],
                capture_output=True,
                text=True,
                timeout=5
            )
            # Mask to 8-bit for cross-platform consistency (Linux masks, Windows doesn't)
            return result.returncode & 0xFF, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return -1, "", "Timeout"
        except Exception as e:
            return -1, "", f"Execution error: {str(e)}"
    
    def test_file(self, source_file, expected_exit_code, description):
        """Test a single file."""
        # Skip invalid example files
        if source_file in self.invalid_files:
            print(f"Skipping: {description} ({source_file}) - invalid example")
            self.skipped.append(source_file)
            return True
        
        print(f"Testing: {description} ({source_file})... ", end="", flush=True)
        
        # Compile
        executable, success, compile_msg = self.compile_and_run(source_file)
        if not success:
            print(f"FAILED")
            self.failed += 1
            self.errors.append(f"{source_file}: {compile_msg}")
            return False
        
        # Run
        exit_code, stdout, stderr = self.run_executable(executable)
        
        # Validate
        if exit_code == expected_exit_code:
            print("PASSED")
            self.passed += 1
            # Clean up
            try:
                executable.unlink()
            except:
                pass
            return True
        else:
            print(f"FAILED")
            self.failed += 1
            msg = f"{source_file}: Expected exit code {expected_exit_code}, got {exit_code}"
            if stderr:
                msg += f" (stderr: {stderr})"
            self.errors.append(msg)
            return False
    
    def test_invalid_file(self, source_file, description):
        """Test an invalid C file - should NOT compile."""
        print(f"Testing: {description} ({source_file})... ", end="", flush=True)
        
        source_path = self.examples_dir / source_file
        if not source_path.exists():
            print("SKIPPED (file not found)")
            self.skipped.append(source_file)
            return True
        
        # Try to compile - should fail
        try:
            result = subprocess.run(
                [sys.executable, str(self.compiler), str(source_path)],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("PASSED (correctly rejected)")
                self.passed += 1
                return True
            else:
                # Check if executable was created
                base_name = source_path.stem
                exe_name = base_name + (".exe" if sys.platform == "win32" else "")
                exe_path = self.examples_dir / exe_name
                if exe_path.exists():
                    exe_path.unlink()
                print("FAILED (should have been rejected)")
                self.failed += 1
                self.errors.append(f"{source_file}: Invalid code was accepted")
                return False
        except Exception as e:
            print(f"ERROR")
            self.failed += 1
            self.errors.append(f"{source_file}: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all test cases."""
        print("=" * 60)
        print("C Compiler Test Suite")
        print("=" * 60)
        print()
        
        for source_file, expected_code, description in self.test_cases:
            self.test_file(source_file, expected_code, description)
        
        print()
        print("=" * 60)
        print(f"Results: {self.passed} passed, {self.failed} failed, {len(self.skipped)} skipped")
        print("=" * 60)
        
        if self.errors:
            print("\nErrors:")
            for error in self.errors:
                print(f"  - {error}")
        
        return self.failed == 0


def main():
    # Get the script directory
    script_dir = Path(__file__).parent
    compiler_path = script_dir / "src" / "driver.py"
    examples_dir = script_dir / "examples"
    
    if not compiler_path.exists():
        print(f"Error: Compiler not found at {compiler_path}", file=sys.stderr)
        return 1
    
    if not examples_dir.exists():
        print(f"Error: Examples directory not found at {examples_dir}", file=sys.stderr)
        return 1
    
    tester = CompilerTester(compiler_path, examples_dir)
    success = tester.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
