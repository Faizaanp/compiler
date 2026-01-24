"""
This module Converts C AST to three-address code
"""

from dataclasses import dataclass
import typing
import parser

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

@dataclass
class Exclamation:
    pass

UnaryOp = typing.Union[Negate, Complement, Exclamation]

@dataclass
class UnaryOperation:
    operator: UnaryOp
    src: Val
    dest: Val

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
class Divide:
    pass

@dataclass
class Remainder:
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
    Add, Subtract, Multiply, Divide, Remainder,
    BitwiseAnd, BitwiseOr, BitwiseXor,
    LeftShift, RightShift,
    LogicalAnd, LogicalOr,
    Equal, NotEqual,
    LessThan, LessOrEqual,
    GreaterThan, GreaterOrEqual
]

@dataclass
class BinaryOperation:
    operator: BinaryOp
    left: Val
    right: Val
    dest: Val

@dataclass
class Return:
    exp: Val

@dataclass
class Label:
    name: str

@dataclass
class Jump:
    label: str
    condition: str
    src: typing.Optional[Val] = None

@dataclass
class Goto:
    label: str

Statement = typing.Union[Return, UnaryOperation, BinaryOperation, Label, Jump, Goto]

@dataclass
class Function:
    name: str
    body: typing.List[Statement]

@dataclass
class Program:
    functions: typing.List[Function]

temp_var_counter = 0
label_counter = 0

def make_new_temp_var() -> str:
    global temp_var_counter
    name = f"t{temp_var_counter}"
    temp_var_counter += 1
    return name

def make_new_label() -> str:
    global label_counter
    name = f"label{label_counter}"
    label_counter += 1
    return name

def convert_binary_operator(op) -> BinaryOp:
    from parser import Add as ParserAdd, Subtract as ParserSubtract
    from parser import Multiply as ParserMultiply, Divide as ParserDivide
    from parser import Remainder as ParserRemainder
    from parser import BitwiseAnd as ParserBitwiseAnd
    from parser import BitwiseOr as ParserBitwiseOr
    from parser import BitwiseXor as ParserBitwiseXor
    from parser import LeftShift as ParserLeftShift
    from parser import RightShift as ParserRightShift
    from parser import LogicalAnd as ParserLogicalAnd
    from parser import LogicalOr as ParserLogicalOr
    from parser import Equal as ParserEqual
    from parser import NotEqual as ParserNotEqual
    from parser import LessThan as ParserLessThan
    from parser import LessOrEqual as ParserLessOrEqual
    from parser import GreaterThan as ParserGreaterThan
    from parser import GreaterOrEqual as ParserGreaterOrEqual
    
    if isinstance(op, ParserAdd):
        return Add()
    elif isinstance(op, ParserSubtract):
        return Subtract()
    elif isinstance(op, ParserMultiply):
        return Multiply()
    elif isinstance(op, ParserDivide):
        return Divide()
    elif isinstance(op, ParserRemainder):
        return Remainder()
    elif isinstance(op, ParserBitwiseAnd):
        return BitwiseAnd()
    elif isinstance(op, ParserBitwiseOr):
        return BitwiseOr()
    elif isinstance(op, ParserBitwiseXor):
        return BitwiseXor()
    elif isinstance(op, ParserLeftShift):
        return LeftShift()
    elif isinstance(op, ParserRightShift):
        return RightShift()
    elif isinstance(op, ParserLogicalAnd):
        return LogicalAnd()
    elif isinstance(op, ParserLogicalOr):
        return LogicalOr()
    elif isinstance(op, ParserEqual):
        return Equal()
    elif isinstance(op, ParserNotEqual):
        return NotEqual()
    elif isinstance(op, ParserLessThan):
        return LessThan()
    elif isinstance(op, ParserLessOrEqual):
        return LessOrEqual()
    elif isinstance(op, ParserGreaterThan):
        return GreaterThan()
    elif isinstance(op, ParserGreaterOrEqual):
        return GreaterOrEqual()
    else:
        raise ValueError(f"Unknown binary operator: {op}")

def emit_tacky_exp(exp, statements: typing.List[Statement]) -> Val:
    
    from parser import Constant as ASTConstant, UnaryExpression as ASTUnary
    from parser import Complement as ParserComplement, Negate as ParserNegate
    from parser import BinaryExpression as ASTBinary
    from parser import Exclamation as ParserExclamation
    from parser import Variable as ASTVariable
    from parser import Assignment as ASTAssignment
    from parser import CompoundAssignment as ASTCompoundAssign
    from parser import Prefixop as ASTPrefix
    from parser import Postfixop as ASTPostfix
    from parser import ConditionalExpression as ASTConditionalExpression

    if isinstance(exp, ASTConstant):
        return Constant(value=exp.value)
    
    elif isinstance(exp, ASTVariable):
        return Variable(name=exp.name)
    
    elif isinstance(exp, ASTAssignment):
        if not isinstance(exp.left, parser.Variable):
            raise ValueError("Invalid lvalue in assignment")
        src = emit_tacky_exp(exp.right, statements)
        dst = Variable(name=exp.left.name)
        statements.append(BinaryOperation(operator=Add(), left=src, right=Constant(0), dest=dst))
        return dst

    elif isinstance(exp, ASTCompoundAssign):
        if not isinstance(exp.left, parser.Variable):
            raise ValueError("Invalid lvalue in compound assignment")
        lhs_val = emit_tacky_exp(exp.left, statements)
        rhs_val = emit_tacky_exp(exp.right, statements)
        op = convert_binary_operator(exp.operator)
        dst = Variable(name=exp.left.name)
        statements.append(BinaryOperation(operator=op, left=lhs_val, right=rhs_val, dest=dst))
        return dst

    elif isinstance(exp, ASTPrefix):
        if not isinstance(exp.operand, parser.Variable):
            raise ValueError("Invalid operand for prefix inc/dec")
        step_op = Add() if exp.operator == '++' else Subtract()
        src = emit_tacky_exp(exp.operand, statements)
        dst = Variable(name=exp.operand.name)
        statements.append(BinaryOperation(operator=step_op, left=src, right=Constant(1), dest=dst))
        return dst

    elif isinstance(exp, ASTPostfix):
        # a++ / a-- : yield old value, then update
        if not isinstance(exp.operand, parser.Variable):
            raise ValueError("Invalid operand for postfix inc/dec")
        step_op = Add() if exp.operator == '++' else Subtract()
        src = emit_tacky_exp(exp.operand, statements)

        # tmp = src (copy)
        tmp_name = make_new_temp_var()
        tmp_var = Variable(name=tmp_name)
        statements.append(BinaryOperation(operator=Add(), left=src, right=Constant(0), dest=tmp_var))

        # dest = src +/- 1 (write back to original variable)
        dst = Variable(name=exp.operand.name)
        statements.append(BinaryOperation(operator=step_op, left=src, right=Constant(1), dest=dst))

        return tmp_var
    
    elif isinstance(exp, ASTUnary):
        src = emit_tacky_exp(exp.operand, statements)
        dst_name = make_new_temp_var()
        dst = Variable(name=dst_name)
        
        if isinstance(exp.operator, ParserComplement):
            tacky_op = Complement()
        elif isinstance(exp.operator, ParserNegate):
            tacky_op = Negate()
        elif isinstance(exp.operator, ParserExclamation):
            tacky_op = Exclamation()
        else:
            raise ValueError(f"Unknown operator: {exp.operator}")
        
        statements.append(UnaryOperation(operator=tacky_op, src=src, dest=dst))
        return dst
    
    elif isinstance(exp, ASTBinary):
        if isinstance(exp.operator, parser.LogicalAnd):
            left = emit_tacky_exp(exp.left, statements)
            dst_name = make_new_temp_var()
            dst = Variable(name=dst_name)

            # dst = left
            statements.append(BinaryOperation(operator=Add(), left=left, right=Constant(0), dest=dst))

            false_label = make_new_label()
            end_label = make_new_label()

            # if dst == 0 jump to false_label
            statements.append(Jump(condition='jz', label=false_label, src=dst))

            right = emit_tacky_exp(exp.right, statements)
            # dst = right
            statements.append(BinaryOperation(operator=Add(), left=right, right=Constant(0), dest=dst))
            statements.append(Jump(condition='jmp', label=end_label))

            # false_label: dst = 0
            statements.append(Label(name=false_label))
            statements.append(BinaryOperation(operator=Add(), left=Constant(0), right=Constant(0), dest=dst))

            # end_label
            statements.append(Label(name=end_label))
            return dst

        elif isinstance(exp.operator, parser.LogicalOr):
            left = emit_tacky_exp(exp.left, statements)
            dst_name = make_new_temp_var()
            dst = Variable(name=dst_name)

            # dst = left
            statements.append(BinaryOperation(operator=Add(), left=left, right=Constant(0), dest=dst))

            true_label = make_new_label()
            end_label = make_new_label()

            # if dst != 0 jump to true_label
            statements.append(Jump(condition='jnz', label=true_label, src=dst))

            right = emit_tacky_exp(exp.right, statements)
            # dst = right
            statements.append(BinaryOperation(operator=Add(), left=right, right=Constant(0), dest=dst))
            statements.append(Jump(condition='jmp', label=end_label))

            # true_label: dst = 1
            statements.append(Label(name=true_label))
            statements.append(BinaryOperation(operator=Add(), left=Constant(1), right=Constant(0), dest=dst))

            # end_label
            statements.append(Label(name=end_label))
            return dst

        else:
            left = emit_tacky_exp(exp.left, statements)
            right = emit_tacky_exp(exp.right, statements)
            dst_name = make_new_temp_var()
            dst = Variable(name=dst_name)
            tacky_op = convert_binary_operator(exp.operator)
            statements.append(BinaryOperation(operator=tacky_op, left=left, right=right, dest=dst))
            return dst
    
    elif isinstance(exp, ASTConditionalExpression):
        condition = emit_tacky_exp(exp.condition, statements)
        false_label = make_new_label()
        end_label = make_new_label()
        statements.append(Jump(condition='jz', label=false_label, src=condition))
        true_val = emit_tacky_exp(exp.true_expr, statements)
        result = Variable(name=make_new_temp_var())
        statements.append(BinaryOperation(operator=Add(), left=true_val, right=Constant(0), dest=result))
        statements.append(Jump(condition='jmp', label=end_label))
        statements.append(Label(name=false_label))
        false_val = emit_tacky_exp(exp.false_expr, statements)
        statements.append(BinaryOperation(operator=Add(), left=false_val, right=Constant(0), dest=result))
        statements.append(Label(name=end_label))
        return result
    
    else:
        raise ValueError(f"Unknown expression type: {type(exp)}")
    
def emit_tacky_return(ret_node, statements: typing.List[Statement]):
    ret_exp = emit_tacky_exp(ret_node.exp, statements)
    statements.append(Return(exp=ret_exp))

def emit_tacky_block(block_node, statements: typing.List[Statement]) -> None:
    for item in block_node.items:
        emit_tacky_block_item(item, statements)

def emit_tacky_function(func_node) -> Function:
    statements: typing.List[Statement] = []
    emit_tacky_block(func_node.body, statements)
    statements.append(Return(exp=Constant(0))) 
    return Function(name=func_node.name, body=statements)

def emit_tacky_program(prog_node) -> Program:
    tacky_func = emit_tacky_function(prog_node.functions)
    return Program(functions=[tacky_func])

def emit_tacky_statement(stmt, statements: typing.List[Statement]) -> None:
    from parser import Return as ASTReturn
    from parser import ExpressionStatement as ASTExpressionStatement
    from parser import Null as ASTNull
    from parser import If as ASTIf
    from parser import Goto as ASTGoto
    from parser import GotoLabel as ASTGotoLabel
    from parser import Compound as ASTCompound
    from parser import Break as ASTBreak
    from parser import Continue as ASTContinue
    from parser import While as ASTWhile
    from parser import For as ASTFor
    from parser import InitDecl as ASTInitDecl
    from parser import InitExp as ASTInitExp
    from parser import DoWhile as ASTDoWhile
    from parser import Switch as ASTSwitch
    from parser import Case as ASTCase
    from parser import Default as ASTDefault

    if isinstance(stmt, ASTReturn):
        ret_exp = emit_tacky_exp(stmt.exp, statements)
        statements.append(Return(exp=ret_exp))
    elif isinstance(stmt, ASTExpressionStatement):
        emit_tacky_exp(stmt.exp, statements)
    elif isinstance(stmt, ASTNull):
        pass
    elif isinstance(stmt, ASTIf):
        condition_val = emit_tacky_exp(stmt.condition, statements)
        else_label = make_new_label() if stmt.else_branch else None
        end_label = make_new_label()
        jump_target = else_label if stmt.else_branch else end_label
        statements.append(Jump(condition='jz', label=jump_target, src=condition_val))
        emit_tacky_statement(stmt.then_branch, statements)
        if stmt.else_branch:
            statements.append(Jump(condition='jmp', label=end_label))
            statements.append(Label(name=else_label))
            emit_tacky_statement(stmt.else_branch, statements)
        statements.append(Label(name=end_label))
    elif isinstance(stmt, ASTGoto):
        statements.append(Goto(label=stmt.label))
    elif isinstance(stmt, ASTGotoLabel):
        statements.append(Label(name=stmt.name))
        emit_tacky_statement(stmt.statement, statements)
    elif isinstance(stmt, ASTCompound):
        emit_tacky_block(stmt.items, statements)
    elif isinstance(stmt, ASTBreak):
        break_label = f"break_{stmt.label}" if stmt.label else "break_unknown"
        statements.append(Jump(condition='jmp', label=break_label))
    elif isinstance(stmt, ASTContinue):
        continue_label = f"continue_{stmt.label}" if stmt.label else f"continue_{make_new_label()}"
        statements.append(Jump(condition='jmp', label=continue_label))
    elif isinstance(stmt, ASTWhile):
        continue_label = f"continue_{stmt.label}" if stmt.label else f"continue_{make_new_label()}"
        break_label = f"break_{stmt.label}" if stmt.label else f"break_{make_new_label()}"

        statements.append(Label(name=continue_label))
        condition_val = emit_tacky_exp(stmt.condition, statements)
        statements.append(Jump(condition='jz', label=break_label, src=condition_val))
        emit_tacky_statement(stmt.body, statements)
        statements.append(Jump(condition='jmp', label=continue_label))
        statements.append(Label(name=break_label))
    elif isinstance(stmt, ASTDoWhile):
        start_label = make_new_label()
        continue_label = f"continue_{stmt.label}" if stmt.label else f"continue_{make_new_label()}"
        break_label = f"break_{stmt.label}" if stmt.label else f"break_{make_new_label()}"

        statements.append(Label(name=start_label))
        emit_tacky_statement(stmt.body, statements)
        statements.append(Label(name=continue_label))
        condition_val = emit_tacky_exp(stmt.condition, statements)
        statements.append(Jump(condition='jnz', label=start_label, src=condition_val))
        statements.append(Label(name=break_label))
    elif isinstance(stmt, ASTFor):
        start_label = make_new_label()
        continue_label = f"continue_{stmt.label}" if stmt.label else f"continue_{make_new_label()}"
        break_label = f"break_{stmt.label}" if stmt.label else f"break_{make_new_label()}"

        if isinstance(stmt.init, ASTInitDecl):
            emit_tacky_declaration(stmt.init.declaration, statements)
        elif isinstance(stmt.init, ASTInitExp):
            if stmt.init.exp is not None:
                emit_tacky_exp(stmt.init.exp, statements)
        statements.append(Label(name=start_label))
        if stmt.condition is not None:
            condition_val = emit_tacky_exp(stmt.condition, statements)
            statements.append(Jump(condition='jz', label=break_label, src=condition_val))
        emit_tacky_statement(stmt.body, statements)
        statements.append(Label(name=continue_label))
        if stmt.post is not None:
            emit_tacky_exp(stmt.post, statements)
        statements.append(Jump(condition='jmp', label=start_label))
        statements.append(Label(name=break_label))
    elif isinstance(stmt, ASTSwitch):
        from semantics.switch_cases import collect_switch_info
        
        switch_info = collect_switch_info(stmt)
        cond = emit_tacky_exp(stmt.expression, statements)
        for value, label in switch_info.cases:
            tmp = make_new_temp_var()
            statements.append(
                BinaryOperation(operator=Equal(), left=cond, right=Constant(value), dest=Variable(tmp))
            )
            statements.append(Jump(condition='jnz', label=label, src=Variable(tmp)))
        if switch_info.default_label:
            statements.append(Jump(condition='jmp', label=switch_info.default_label))
        else:
            statements.append(Jump(condition='jmp', label=switch_info.end_label))
        emit_tacky_statement_with_switch(stmt.body, statements, switch_info)
        statements.append(Label(name=switch_info.end_label))
    elif isinstance(stmt, ASTCase):
        raise ValueError("case statement outside switch")
    elif isinstance(stmt, ASTDefault):
        raise ValueError("default statement outside switch")
    else:
        raise ValueError(f"Unknown statement type: {type(stmt)}")
# ------------------------------------------------------------
def emit_tacky_statement_with_switch(stmt, statements: typing.List[Statement], switch_info) -> None:
    """
    Special version of emit_tacky_statement that handles Case/Default with switch_info.
    This is called when emitting the body of a switch statement.
    """
    from parser import Case as ASTCase
    from parser import Default as ASTDefault
    from parser import Compound as ASTCompound
    from parser import If as ASTIf
    from parser import While as ASTWhile
    from parser import DoWhile as ASTDoWhile
    from parser import For as ASTFor
    from parser import BlockItemStatement as ASTBlockItemStatement
    
    if isinstance(stmt, ASTCase):
        # Find the label for this case value
        case_label = None
        for value, label in switch_info.cases:
            if value == stmt.value:
                case_label = label
                break
        if case_label:
            statements.append(Label(name=case_label))
        emit_tacky_statement_with_switch(stmt.statement, statements, switch_info)
    elif isinstance(stmt, ASTDefault):
        if switch_info.default_label:
            statements.append(Label(name=switch_info.default_label))
        emit_tacky_statement_with_switch(stmt.statement, statements, switch_info)
    elif isinstance(stmt, ASTCompound):
        # Handle compound statements by recursing into items
        for item in stmt.items.items:
            if isinstance(item, ASTBlockItemStatement):
                emit_tacky_statement_with_switch(item.statement, statements, switch_info)
            else:
                # Declaration
                emit_tacky_block_item(item, statements)
    elif isinstance(stmt, ASTIf):
        # For if statements, we need to handle both branches with switch_info
        condition_val = emit_tacky_exp(stmt.condition, statements)
        else_label = make_new_label() if stmt.else_branch else None
        end_label = make_new_label()
        jump_target = else_label if stmt.else_branch else end_label
        statements.append(Jump(condition='jz', label=jump_target, src=condition_val))
        emit_tacky_statement_with_switch(stmt.then_branch, statements, switch_info)
        if stmt.else_branch:
            statements.append(Jump(condition='jmp', label=end_label))
            statements.append(Label(name=else_label))
            emit_tacky_statement_with_switch(stmt.else_branch, statements, switch_info)
        statements.append(Label(name=end_label))
    elif isinstance(stmt, (ASTWhile, ASTDoWhile, ASTFor)):
        # For loops, recursively emit body with switch_info
        # But the loop structure itself uses regular emit
        # Actually, this is complex - for now, just emit normally
        emit_tacky_statement(stmt, statements)
    else:
        # For all other statements, use regular emit
        emit_tacky_statement(stmt, statements)
    
def emit_tacky_declaration(decl, statements: typing.List[Statement]) -> None:

    if decl.initializer is None:
        return
    
    src = emit_tacky_exp(decl.initializer, statements)
    dst = Variable(name=decl.name)
    statements.append(BinaryOperation(operator=Add(), left=src, right=Constant(0), dest=dst))

def emit_tacky_block_item(item, statements: typing.List[Statement]) -> None:
    from parser import BlockItemDeclaration as ASTBlockItemDeclaration
    from parser import BlockItemStatement as ASTBlockItemStatement

    if isinstance(item, ASTBlockItemDeclaration):
        emit_tacky_declaration(item.declaration, statements)
    elif isinstance(item, ASTBlockItemStatement):
        emit_tacky_statement(item.statement, statements)
    else:
        raise ValueError(f"Unknown block item type: {type(item)}")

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
        if isinstance(node.operator, Complement):
            op_name = "Complement"
        elif isinstance(node.operator, Negate):
            op_name = "Negate"
        elif isinstance(node.operator, Exclamation):
            op_name = "Exclamation"
        else:
            op_name = "UnknownOp"
        return (f"{prefix}UnaryOperation ({op_name}):\n"
                f"{pretty_print_tacky_ast(node.src, indent + 2)} -> "
                f"{pretty_print_tacky_ast(node.dest, indent + 2)}")
    elif isinstance(node, Constant):
        return f"{prefix}Constant: {node.value}"
    elif isinstance(node, Variable):
        return f"{prefix}Variable: {node.name}"
    elif isinstance(node, BinaryOperation):
        if isinstance(node.operator, Add):
            op_name = "Add"
        elif isinstance(node.operator, Subtract):
            op_name = "Subtract"
        elif isinstance(node.operator, Multiply):
            op_name = "Multiply"
        elif isinstance(node.operator, Divide):
            op_name = "Divide"
        elif isinstance(node.operator, Remainder):
            op_name = "Remainder"
        elif isinstance(node.operator, BitwiseAnd):
            op_name = "BitwiseAnd"
        elif isinstance(node.operator, BitwiseOr):
            op_name = "BitwiseOr"
        elif isinstance(node.operator, BitwiseXor):
            op_name = "BitwiseXor"
        elif isinstance(node.operator, LeftShift):
            op_name = "LeftShift"
        elif isinstance(node.operator, RightShift):
            op_name = "RightShift"
        elif isinstance(node.operator, LogicalAnd):
            op_name = "LogicalAnd" 
        elif isinstance(node.operator, LogicalOr):
            op_name = "LogicalOr"
        elif isinstance(node.operator, Equal):
            op_name = "Equal"
        elif isinstance(node.operator, NotEqual):
            op_name = "NotEqual"
        elif isinstance(node.operator, LessThan):
            op_name = "LessThan"
        elif isinstance(node.operator, LessOrEqual):
            op_name = "LessOrEqual"
        elif isinstance(node.operator, GreaterThan):
            op_name = "GreaterThan"
        elif isinstance(node.operator, GreaterOrEqual):
            op_name = "GreaterOrEqual"
        else:
            op_name = "UnknownOp"
        return (f"{prefix}BinaryOperation ({op_name}):\n"
                f"{pretty_print_tacky_ast(node.left, indent + 2)} , "
                f"{pretty_print_tacky_ast(node.right, indent + 2)} -> "
                f"{pretty_print_tacky_ast(node.dest, indent + 2)}")
    elif isinstance(node, Label):
        return f"{prefix}Label: {node.name}"
    elif isinstance(node, Goto):
        return f"{prefix}Goto: {node.label}"
    elif isinstance(node, Jump):
        return f"{prefix}Jump(label='{node.label}', condition='{node.condition}')"
    return f"{prefix}{node}"

def emit_tacky(ast):
    """
    Args:
        ast: Abstract syntax tree from the parser

    Returns:
        Tacky representation of the program
    """
    return emit_tacky_program(ast)