# Compiler Flow Documentation

This document provides a detailed explanation of how the C compiler works, from source code to executable. The compiler follows a multi-stage pipeline architecture, transforming C source code through various intermediate representations before producing machine code.

## Table of Contents

1. [Overview](#overview)
2. [Compilation Pipeline](#compilation-pipeline)
3. [Detailed Stage Descriptions](#detailed-stage-descriptions)
4. [Data Flow Example](#data-flow-example)
5. [Key Modules](#key-modules)

---

## Overview

This is a subset-C compiler written in Python that compiles C source code to x86-64 assembly. It supports a limited but functional subset of C, including:
- Integer arithmetic and bitwise operations
- Variables with lexical scoping
- Control flow (if/else, loops, switch, goto)
- Expressions (unary, binary, ternary, assignments)

The compiler uses a traditional multi-pass design with clear separation between stages.

---

## Compilation Pipeline

The compiler follows a seven-stage pipeline:

```
┌──────────────┐
│ Source Code  │  (foo.c)
│   (.c file)  │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│  1. PREPROCESSING    │  (Uses GCC preprocessor)
│     (gcc -E -P)      │  - Expands #include, #define
└──────┬───────────────┘  - Removes comments
       │                  - Outputs .i file
       ▼
┌──────────────────────┐
│  2. LEXICAL          │  (lexer.py)
│     ANALYSIS         │  - Tokenization
│     (Lexing)         │  - Pattern matching
└──────┬───────────────┘  - Character stream → Token stream
       │
       ▼
┌──────────────────────┐
│  3. SYNTAX           │  (parser.py)
│     ANALYSIS         │  - Recursive descent parsing
│     (Parsing)        │  - Token stream → AST
└──────┬───────────────┘  - Syntax validation
       │
       ▼
┌──────────────────────┐
│  4. SEMANTIC         │  (semantics/*.py)
│     ANALYSIS         │  - Variable resolution
│                      │  - Scope checking
│                      │  - Label resolution
└──────┬───────────────┘  - Loop labeling
       │
       ▼
┌──────────────────────┐
│  5. TACKY            │  (tacky.py)
│     GENERATION       │  - Three-Address Code
│     (IR)             │  - Intermediate representation
└──────┬───────────────┘  - Simplifies expressions
       │
       ▼
┌──────────────────────┐
│  6. CODE             │  (codegen.py)
│     GENERATION       │  - ASM instruction selection
│                      │  - Register allocation
└──────┬───────────────┘  - Outputs .s file
       │
       ▼
┌──────────────────────┐
│  7. ASSEMBLY &       │  (Uses GCC assembler/linker)
│     LINKING          │  - Machine code generation
│     (gcc)            │  - Executable creation
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│   EXECUTABLE         │  (foo)
└──────────────────────┘
```

---

## Detailed Stage Descriptions

### Stage 1: Preprocessing

**Module**: External (GCC preprocessor)  
**Input**: Source C file (`.c`)  
**Output**: Preprocessed file (`.i`)

The preprocessing stage uses the system GCC preprocessor to handle:
- **Macro expansion**: `#define` directives
- **File inclusion**: `#include` directives
- **Comment removal**: Both `//` and `/* */` styles
- **Conditional compilation**: `#ifdef`, `#ifndef`, etc.

**Example transformation**:
```c
// Input: foo.c
#define MAX 100
int main(void) {
    return MAX;  // This is the maximum
}

// Output: foo.i
int main(void) {
    return 100;
}
```

**Implementation**: `driver.py::preprocess()`
```python
cmd = ["gcc", "-E", "-P", source_file, "-o", preprocessed_file]
```

---

### Stage 2: Lexical Analysis (Lexing)

**Module**: `lexer.py`  
**Input**: Preprocessed source code (string)  
**Output**: List of tokens

The lexer (tokenizer) converts the character stream into a sequence of tokens. Each token represents a meaningful unit of the language.

**Token Types** (defined in `TokenType` enum):
- **Keywords**: `int`, `return`, `if`, `else`, `while`, `for`, `switch`, `case`, `default`, `goto`, `break`, `continue`, `do`, `void`
- **Identifiers**: Variable and function names (`[a-zA-Z_][a-zA-Z0-9_]*`)
- **Constants**: Integer literals (`[0-9]+`)
- **Operators**: Unary (`~`, `-`, `!`), Binary (`+`, `-`, `*`, `/`, `%`, `&`, `|`, `^`, `<<`, `>>`, `&&`, `||`, `==`, `!=`, `<`, `>`, `<=`, `>=`)
- **Assignment**: `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `|=`, `^=`, `<<=`, `>>=`
- **Punctuation**: `(`, `)`, `{`, `}`, `;`, `:`, `?`
- **Increment/Decrement**: `++`, `--`

**Algorithm**:
1. Skip whitespace
2. Try to match longest token pattern at current position
3. Validate word boundaries for identifiers/keywords
4. Advance position and repeat
5. Emit `EOF` token at end

**Example transformation**:
```c
// Input string
int a = 5 + 3;

// Output tokens
Token(INT)
Token(IDENTIFIER, "a")
Token(ASSIGN)
Token(CONSTANT, "5")
Token(PLUS)
Token(CONSTANT, "3")
Token(SEMICOLON)
Token(EOF)
```

**Key Class**: `Lexer`
- `tokenize()`: Main entry point
- `match_token()`: Pattern matching with regex
- `is_word_boundary()`: Ensures complete token match

---

### Stage 3: Syntax Analysis (Parsing)

**Module**: `parser.py`  
**Input**: List of tokens  
**Output**: Abstract Syntax Tree (AST)

The parser builds a tree representation of the program structure using **recursive descent parsing** with **operator precedence climbing** for expressions.

**AST Node Types**:

**Program Structure**:
- `Program`: Root node containing function(s)
- `Function`: Function definition with name and body
- `Block`: List of block items (statements/declarations)

**Statements**:
- `Return`: Return statement with expression
- `ExpressionStatement`: Expression used as statement
- `Null`: Empty statement (`;`)
- `If`: Conditional with optional else branch
- `While`, `DoWhile`, `For`: Loop constructs
- `Break`, `Continue`: Loop control
- `Switch`, `Case`, `Default`: Multi-way branching
- `Goto`, `GotoLabel`: Labeled jumps
- `Compound`: Block statement with lexical scope

**Expressions**:
- `Constant`: Integer literal
- `Variable`: Variable reference
- `UnaryExpression`: Unary operation (`~`, `-`, `!`)
- `BinaryExpression`: Binary operation (`+`, `-`, `*`, `/`, etc.)
- `Assignment`: Variable assignment (`=`)
- `CompoundAssignment`: Compound assignment (`+=`, `-=`, etc.)
- `Prefixop`, `Postfixop`: Increment/decrement (`++`, `--`)
- `ConditionalExpression`: Ternary operator (`? :`)

**Declarations**:
- `Declaration`: Variable declaration with optional initializer

**Operator Precedence** (highest to lowest):
1. Prefix `++`, `--` (prefix)
2. Unary: `~`, `-`, `!`
3. Postfix `++`, `--`
4. Multiplicative: `*`, `/`, `%` (precedence 50)
5. Additive: `+`, `-` (precedence 45)
6. Shift: `<<`, `>>` (precedence 40)
7. Relational: `<`, `>`, `<=`, `>=` (precedence 38)
8. Equality: `==`, `!=` (precedence 36)
9. Bitwise AND: `&` (precedence 35)
10. Bitwise XOR: `^` (precedence 33)
11. Bitwise OR: `|` (precedence 31)
12. Logical AND: `&&` (precedence 25)
13. Logical OR: `||` (precedence 20)
14. Ternary: `?:` (precedence 3)
15. Assignment: `=`, `+=`, etc. (precedence 1, right-associative)

**Parsing Algorithm**:
- **Top-down recursive descent**: Each grammar rule becomes a function
- **Operator precedence climbing**: For expression parsing
- **Lookahead**: Peek at next token without consuming

**Example transformation**:
```c
// Input tokens for: int a = 5 + 3;
Token(INT), Token(IDENTIFIER, "a"), Token(ASSIGN), 
Token(CONSTANT, "5"), Token(PLUS), Token(CONSTANT, "3"), 
Token(SEMICOLON)

// Output AST
Declaration(
    name="a",
    initializer=BinaryExpression(
        operator=Add(),
        left=Constant(5),
        right=Constant(3)
    )
)
```

**Key Functions**:
- `parse_program()`: Entry point, parses entire program
- `parse_function()`: Parses function definition
- `parse_block()`: Parses block of statements
- `parse_statement()`: Parses individual statement
- `parse_expression()`: Precedence climbing for expressions
- `parse_factor()`: Parses primary expressions

---

### Stage 4: Semantic Analysis

**Module**: `semantics/` directory  
**Input**: AST  
**Output**: Validated and annotated AST

This stage performs multiple passes to validate and annotate the AST:

#### 4a. Variable Resolution (`variable_resolution.py`)

**Purpose**: Resolve variable references and enforce scoping rules

**Operations**:
- Track variable declarations in each scope
- Verify variables are declared before use
- Handle block scoping (new scope for `{ }` blocks)
- Detect duplicate declarations in same scope
- Assign unique identifiers to variables

**Error Detection**:
- Undeclared variable usage
- Duplicate variable declarations
- Invalid lvalues in assignments

**Example**:
```c
int main(void) {
    int x = 5;           // Declare x in outer scope
    {
        int x = 10;      // OK: New scope, different x
        int y = x + 1;   // Uses inner x (10)
    }
    int z = x + 1;       // Uses outer x (5)
    // int w = y;        // ERROR: y not in scope
}
```

#### 4b. Label Resolution (`label_resolutuon.py`)

**Purpose**: Resolve `goto` statements and validate labels

**Operations**:
- Collect all labels in function
- Verify each `goto` references an existing label
- Check for duplicate label definitions
- Resolve label references

**Error Detection**:
- Undefined label in `goto`
- Duplicate label definitions
- Labels outside function scope

**Example**:
```c
int main(void) {
    int x = 0;
    goto end;        // Forward reference OK
    x = 5;
end:                 // Label definition
    return x;
}
```

#### 4c. Loop Labeling (`loop_labeling.py`)

**Purpose**: Assign unique labels to loops for break/continue

**Operations**:
- Assign unique label to each loop construct
- Store label in `Break` and `Continue` nodes
- Validate break/continue are inside loops

**Error Detection**:
- `break` or `continue` outside loop
- `break` outside switch/loop

**Example**:
```c
// Before loop labeling
while (x < 10) {
    if (x == 5) break;
    x++;
}

// After loop labeling (internal representation)
While(condition=..., body=..., label="loop_1")
    Break(label="loop_1")
```

#### 4d. Switch Case Validation (`switch_cases.py`)

**Purpose**: Validate switch statements and case labels

**Operations**:
- Track case values in each switch
- Verify at most one default label
- Detect duplicate case values
- Validate cases appear only inside switch

**Error Detection**:
- Case/default outside switch
- Duplicate case values
- Multiple default labels

---

### Stage 5: TACKY Generation (Intermediate Representation)

**Module**: `tacky.py`  
**Input**: Validated AST  
**Output**: TACKY IR (Three-Address Code)

TACKY (Three-Address Code KompileY) is an intermediate representation that simplifies complex expressions into simple three-address instructions. Each instruction has at most one operator and typically involves a destination and one or two operands.

**Why TACKY?**
- Simplifies code generation
- Makes optimization easier
- Bridges high-level AST and low-level assembly
- Explicit temporary variables and control flow

**TACKY Instruction Types**:

**Value Instructions**:
- `UnaryOperation`: `dest = op src` (e.g., `t1 = -t0`)
- `BinaryOperation`: `dest = src1 op src2` (e.g., `t2 = t0 + t1`)
- `Copy`: `dest = src`

**Control Flow**:
- `Label`: Target for jumps
- `Jump`: Unconditional jump
- `JumpIfZero`: Conditional jump (if value is 0)
- `JumpIfNotZero`: Conditional jump (if value is not 0)

**Function Operations**:
- `Return`: Return from function

**Values**:
- `Constant`: Integer literal
- `Variable`: Named variable or temporary

**Expression Transformation Examples**:

```c
// Complex expression
int result = (a + b) * (c - d);

// TACKY representation
t0 = a + b
t1 = c - d
t2 = t0 * t1
result = t2
```

```c
// Logical AND (short-circuit evaluation)
int result = a && b;

// TACKY representation
t0 = a
JumpIfZero t0, skip_and
t0 = b
skip_and:
result = t0
```

```c
// If statement
if (x > 5) {
    y = 1;
} else {
    y = 0;
}

// TACKY representation
t0 = x > 5
JumpIfZero t0, else_branch
y = 1
Jump end_if
else_branch:
y = 0
end_if:
```

**Control Flow Handling**:
- **Short-circuit evaluation**: `&&` and `||` use conditional jumps
- **Ternary operator**: Converted to if-else pattern
- **Loops**: Converted to labels and jumps
- **Switch**: Converted to series of comparisons and jumps

**Key Functions**:
- `emit_tacky()`: Main entry point
- `emit_tacky_expression()`: Converts expression to TACKY
- `emit_tacky_statement()`: Converts statement to TACKY
- `make_temporary()`: Generates unique temporary variable names

---

### Stage 6: Code Generation

**Module**: `codegen.py`  
**Input**: TACKY IR  
**Output**: Assembly instructions (data structure)

The code generation stage translates TACKY IR to x86-64 assembly instructions. This involves:

**Major Tasks**:

1. **Instruction Selection**: Map TACKY instructions to assembly
2. **Register Allocation**: Assign variables to stack locations
3. **Calling Convention**: Follow x86-64 System V ABI
4. **Pseudo-register Replacement**: Replace temporaries with stack locations

**Assembly Instruction Types**:

**Data Movement**:
- `Mov src, dst`: Move data between locations

**Arithmetic/Logic**:
- `Unary`: Single operand operations (`neg`, `not`)
- `Binary`: Two operand operations (`add`, `sub`, `imul`, `and`, `or`, `xor`, `sal`, `sar`)
- `Idiv`: Signed division (special handling)
- `Cmp`: Comparison for conditional operations
- `SetCC`: Set byte based on condition codes

**Control Flow**:
- `Jmp`: Unconditional jump
- `JmpCC`: Conditional jump (je, jne, jl, jg, etc.)
- `Label`: Named location
- `Ret`: Return from function

**Function Operations**:
- `AllocateStack`: Reserve stack space
- `DeallocateStack`: Release stack space (optional)

**Operand Types**:
- `Imm`: Immediate value (constant)
- `Register`: Hardware register (rax, rbx, etc.)
- `PseudoRegister`: Temporary (replaced in later pass)
- `StackLocation`: Memory location on stack

**Calling Convention (x86-64 System V ABI)**:
- Return value in `%rax`
- Stack grows downward
- Stack alignment: 16-byte boundary
- Frame pointer: `%rbp`
- Stack pointer: `%rsp`

**Register Allocation**:
This compiler uses a simple stack-based allocation:
1. All variables and temporaries go on the stack
2. Calculate stack space needed (4 bytes per int)
3. Align stack to 16-byte boundary
4. Use `%rbp` as frame base, negative offsets for variables

**Example Transformation**:

```c
// C code
int main(void) {
    int a = 5;
    int b = a + 3;
    return b;
}

// TACKY IR
a = 5
t0 = a + 3
b = t0
return b

// Assembly (conceptual)
main:
    push %rbp
    mov %rsp, %rbp
    sub $16, %rsp              # Allocate stack (aligned)
    
    mov $5, -4(%rbp)           # a = 5
    mov -4(%rbp), %eax         # Load a
    add $3, %eax               # Add 3
    mov %eax, -8(%rbp)         # Store to t0
    mov -8(%rbp), %eax         # b = t0
    mov %eax, -12(%rbp)
    
    mov -12(%rbp), %eax        # Return b
    mov %rbp, %rsp
    pop %rbp
    ret
```

**Key Functions**:
- `generate_assembly()`: Main entry point
- `generate_function()`: Process one function
- `generate_instructions()`: Convert TACKY to assembly
- `replace_pseudoregisters()`: Assign stack locations
- `fixup_instructions()`: Fix invalid instruction forms

**Optimization Note**: This is a basic compiler. Real compilers would:
- Use hardware registers for frequently used variables
- Eliminate redundant loads/stores
- Perform dead code elimination
- Apply peephole optimizations

---

### Stage 7: Emission and Assembly

**Emission Module**: `emit.py`  
**Input**: Assembly instruction data structure  
**Output**: Assembly text file (`.s`)

**Assembly Module**: External (GCC)  
**Input**: Assembly file (`.s`)  
**Output**: Executable binary

#### Emission (`emit.py`)

The emitter converts the assembly data structure into AT&T syntax text format:

**AT&T Syntax Features**:
- Source before destination: `mov %rax, %rbx` (move rax to rbx)
- Register prefix: `%` (e.g., `%rax`, `%rbp`)
- Immediate prefix: `$` (e.g., `$5`, `$100`)
- Size suffixes: `b` (byte), `w` (word), `l` (long), `q` (quad)

**Output Format**:
```asm
    .globl _main          # Make main visible to linker
_main:                     # Function label (macOS uses _ prefix)
    pushq %rbp            # Save old frame pointer
    movq %rsp, %rbp       # Set up new frame pointer
    subq $16, %rsp        # Allocate stack space
    
    movl $5, -4(%rbp)     # Instructions...
    ...
    
    movq %rbp, %rsp       # Restore stack pointer
    popq %rbp             # Restore frame pointer
    ret                    # Return to caller
```

**Key Functions**:
- `emit()`: Main entry point, writes assembly to file
- `emit_function()`: Format function assembly
- `emit_instruction()`: Format individual instruction
- `format_operand()`: Format operand for AT&T syntax

#### Assembly and Linking

Uses GCC to assemble and link:

```bash
gcc foo.s -o foo
```

**Process**:
1. **Assembler**: Converts assembly to object code (`.o`)
   - Translates mnemonics to machine code
   - Resolves local labels
   - Creates symbol table

2. **Linker**: Creates executable
   - Combines object files
   - Resolves external symbols
   - Adds C runtime startup code
   - Sets up program headers
   - Produces final executable

**Implementation**: `driver.py::assemble_and_link()`

---

## Data Flow Example

Let's trace a complete example through all stages:

### Source Code (`example.c`)
```c
int main(void) {
    int x = 5;
    int y = x + 3;
    return y;
}
```

### Stage 1: After Preprocessing (`example.i`)
```c
int main(void) {
    int x = 5;
    int y = x + 3;
    return y;
}
```
(No changes - no macros or includes)

### Stage 2: After Lexing
```
Token(INT)
Token(IDENTIFIER, "main")
Token(OPEN_PARA)
Token(VOID)
Token(CLOSE_PARA)
Token(OPEN_BRACE)
Token(INT)
Token(IDENTIFIER, "x")
Token(ASSIGN)
Token(CONSTANT, "5")
Token(SEMICOLON)
Token(INT)
Token(IDENTIFIER, "y")
Token(ASSIGN)
Token(IDENTIFIER, "x")
Token(PLUS)
Token(CONSTANT, "3")
Token(SEMICOLON)
Token(RETURN)
Token(IDENTIFIER, "y")
Token(SEMICOLON)
Token(CLOSE_BRACE)
Token(EOF)
```

### Stage 3: After Parsing (AST)
```
Program:
  Function: main
    D:
      Declaration: x
        Constant: 5
    D:
      Declaration: y
        Binary (Add):
          Var: x
          Constant: 3
    S:
      Return:
        Var: y
```

### Stage 4: After Semantic Analysis
```
Program:
  Function: main
    D:
      Declaration: x.0    # Unique identifier assigned
        Constant: 5
    D:
      Declaration: y.1    # Unique identifier assigned
        Binary (Add):
          Var: x.0        # Resolved reference
          Constant: 3
    S:
      Return:
        Var: y.1          # Resolved reference
```

### Stage 5: After TACKY Generation
```
Function: main
  x.0 = 5
  tmp.0 = x.0 + 3
  y.1 = tmp.0
  return y.1
```

### Stage 6: After Code Generation
```
Function: main
  AllocateStack(16)
  Mov(Imm(5), Stack(-4))                    # x.0 = 5
  Mov(Stack(-4), Reg(R10D))                 # Load x.0
  Mov(Reg(R10D), Stack(-8))                 # Store to tmp.0
  Mov(Imm(3), Reg(R11D))                    # Load 3
  Binary(Add, Reg(R11D), Stack(-8))         # tmp.0 = tmp.0 + 3
  Mov(Stack(-8), Reg(R10D))                 # Load tmp.0
  Mov(Reg(R10D), Stack(-12))                # y.1 = tmp.0
  Mov(Stack(-12), Reg(EAX))                 # Load y.1 to return register
  Ret
```

### Stage 7: After Emission (`example.s`)
```asm
    .globl _main
_main:
    pushq %rbp
    movq %rsp, %rbp
    subq $16, %rsp
    
    movl $5, -4(%rbp)
    movl -4(%rbp), %r10d
    movl %r10d, -8(%rbp)
    movl $3, %r11d
    addl %r11d, -8(%rbp)
    movl -8(%rbp), %r10d
    movl %r10d, -12(%rbp)
    movl -12(%rbp), %eax
    
    movq %rbp, %rsp
    popq %rbp
    ret
```

### Final: Executable Binary
Machine code that can be executed directly by the CPU.

---

## Key Modules

### `driver.py`
**Purpose**: Main driver coordinating all compilation stages

**Key Functions**:
- `main()`: Parses arguments and orchestrates compilation
- `preprocess()`: Invokes GCC preprocessor
- `assemble_and_link()`: Invokes GCC assembler/linker

**Command-line Options**:
- `--lex`: Stop after lexing, optionally show tokens
- `--parse`: Stop after parsing, optionally show AST
- `--validate`: Stop after semantic analysis
- `--tacky`: Stop after TACKY generation
- `--codegen`: Stop after code generation
- `-S`: Generate assembly file but don't assemble
- `--debug`: Print debug output at each stage

### `lexer.py`
**Purpose**: Tokenization

**Key Classes**:
- `TokenType`: Enum of all token types
- `Token`: Data class representing a token
- `Lexer`: Tokenizer implementation

**Key Features**:
- Regex-based pattern matching
- Keyword recognition
- Word boundary checking
- Error reporting with position

### `parser.py`
**Purpose**: Syntax analysis and AST construction

**Key Classes**:
- `parser`: Recursive descent parser
- AST node classes: `Program`, `Function`, `Expression`, `Statement`, etc.

**Key Algorithms**:
- Recursive descent parsing
- Operator precedence climbing
- Lookahead for disambiguation

### `semantics/`
**Purpose**: Semantic validation and annotation

**Modules**:
- `variable_resolution.py`: Variable scoping and resolution
- `label_resolutuon.py`: Goto label resolution
- `loop_labeling.py`: Break/continue target resolution
- `switch_cases.py`: Switch statement validation

### `tacky.py`
**Purpose**: IR generation

**Key Functions**:
- `emit_tacky()`: Convert AST to TACKY
- Expression/statement conversion functions
- Temporary variable generation
- Control flow handling

### `codegen.py`
**Purpose**: Assembly generation

**Key Functions**:
- `generate_assembly()`: Main entry point
- `generate_function()`: Function code generation
- `replace_pseudoregisters()`: Register allocation
- `fixup_instructions()`: Instruction legalization

### `emit.py`
**Purpose**: Assembly text emission

**Key Functions**:
- `emit()`: Write assembly to file
- `emit_function()`: Format function
- `emit_instruction()`: Format instruction
- `format_operand()`: Format operand in AT&T syntax

---

## Development and Testing

### Running the Compiler

**Full compilation**:
```bash
python compile examples/var_test.c
./examples/var_test
echo $?  # Print exit code
```

**View intermediate stages**:
```bash
# View tokens
python compile examples/var_test.c --lex --debug

# View AST
python compile examples/var_test.c --parse --debug

# View validated AST
python compile examples/var_test.c --validate --debug

# View TACKY IR
python compile examples/var_test.c --tacky --debug

# View assembly
python compile examples/var_test.c --codegen --debug

# Generate assembly file only
python compile examples/var_test.c -S
cat examples/var_test.s
```

### Testing

The compiler includes a comprehensive test suite (`test_compiler_basic.py`) that:
- Tests valid programs for correct output
- Tests invalid programs for proper error detection
- Covers all language features
- Verifies each compilation stage

Run tests:
```bash
python test_compiler_basic.py
```

---

## Future Enhancements

Potential improvements to this compiler:

1. **More Data Types**: `char`, `long`, `float`, `double`, arrays, pointers, structs
2. **Better Register Allocation**: Use hardware registers, not just stack
3. **Optimization**: Constant folding, dead code elimination, common subexpression elimination
4. **Multiple Functions**: Support calling functions, function parameters
5. **Standard Library**: Link with standard C library functions
6. **Better Error Messages**: Line numbers, context, suggestions
7. **More Targets**: Support other architectures (ARM, RISC-V)

---

## Conclusion

This compiler demonstrates the fundamental concepts of compilation:
- Lexical analysis breaks text into tokens
- Parsing builds a structured representation
- Semantic analysis validates and resolves references
- IR simplifies and normalizes operations
- Code generation produces machine-specific instructions
- Assembly and linking create executable code

Each stage transforms the program representation to be closer to executable machine code while maintaining correctness and enabling validation and optimization.
