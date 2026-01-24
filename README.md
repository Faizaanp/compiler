# C Compiler

A compiler for a subset of C, written in Python. Compiles C source code to x86-64 assembly.

## Supported Features

### Data Types
- `int` (32-bit signed integers)

### Operators

**Unary Operators:**
- `~` (bitwise complement)
- `-` (negation)
- `!` (logical NOT)
- `++` (prefix and postfix increment)
- `--` (prefix and postfix decrement)

**Binary Arithmetic Operators:**
- `+` (addition)
- `-` (subtraction)
- `*` (multiplication)
- `/` (division)
- `%` (remainder)

**Binary Bitwise Operators:**
- `&` (bitwise AND)
- `|` (bitwise OR)
- `^` (bitwise XOR)
- `<<` (left shift)
- `>>` (right shift)

**Logical Operators:**
- `&&` (logical AND)
- `||` (logical OR)

**Comparison Operators:**
- `==` (equal)
- `!=` (not equal)
- `<` (less than)
- `>` (greater than)
- `<=` (less than or equal)
- `>=` (greater than or equal)

**Assignment Operators:**
- `=` (simple assignment)
- `+=`, `-=`, `*=`, `/=`, `%=` (compound assignment)
- `&=`, `|=`, `^=`, `<<=`, `>>=` (bitwise compound assignment)

### Language Features
- Variable declarations and assignments
- Return statements
- If/else statements and ternary conditionals (`?:`)
- Loops: `while`, `do-while`, `for`
- Break and continue statements
- Switch statements with case and default labels
- Goto with labeled statements
- Compound statements with lexical scoping
- Single function programs (`int main(void)`)

### Compiler Stages
1. **Preprocessing** (via system preprocessor)
2. **Lexical Analysis** (tokenization)
3. **Parsing** (AST generation)
4. **Semantic Analysis** (variable resolution, scope checking)
5. **TACKY Generation** (three-address code intermediate representation)
6. **Code Generation** (x86-64 assembly)
7. **Assembly and Linking** (via system assembler/linker)

## Usage

```bash
python compile <source.c> [options]
```

### Options
- `--lex` - Stop after lexical analysis
- `--parse` - Stop after parsing
- `--validate` - Stop after semantic analysis
- `--tacky` - Stop after TACKY generation
- `--codegen` - Stop after code generation
- `-S` - Stop after assembly emission
- `--debug` - Print debug output at each stage

## Examples

```bash
# Full compilation
python compile examples/var_test.c

# View AST
python compile examples/var_test.c --parse --debug

# View TACKY IR
python compile examples/var_test.c --tacky --debug
```
