"""
This modeule perform variable resolution and semantic analysis.
"""

import typing

from parser import (
    Program, Function, BlockItemStatement, BlockItemDeclaration, Declaration,
    Statement, Return, ExpressionStatement, Null,
    Expression, Constant, Variable, UnaryExpression, BinaryExpression, Assignment, CompoundAssignment, Prefixop, Postfixop,
    If, ConditionalExpression, Goto, GotoLabel
)

temp_var_counter = 0

def generate_temp_var(original_name: str) -> str:
    global temp_var_counter
    temp_var_name = f"{original_name}.{temp_var_counter}"
    temp_var_counter += 1
    return temp_var_name

def resolve_expression(exp: Expression, var_map: dict) -> Expression:
    if isinstance(exp, Constant):
        return exp
    elif isinstance(exp, Variable):
        if exp.name not in var_map:
            raise Exception(f"Variable '{exp.name}' used before declaration.")
        return Variable(name=var_map[exp.name])
    elif isinstance(exp, UnaryExpression):
        return UnaryExpression(
            operator=exp.operator,
            operand=resolve_expression(exp.operand, var_map)
        )
    elif isinstance(exp, BinaryExpression):
        return BinaryExpression(
            operator=exp.operator,
            left=resolve_expression(exp.left, var_map),
            right=resolve_expression(exp.right, var_map)
        )
    elif isinstance(exp, Assignment):
        if not isinstance(exp.left, Variable):
            raise Exception("Invalid lvalue in assignment")
        if exp.left.name not in var_map:
            raise Exception(f"Variable '{exp.left.name}' used before declaration.")
        return Assignment(
            left=Variable(name=var_map[exp.left.name]),
            right=resolve_expression(exp.right, var_map)
        )
    elif isinstance(exp, CompoundAssignment):
        if not isinstance(exp.left, Variable):
            raise Exception("Invalid lvalue in compound assignment")
        if exp.left.name not in var_map:
            raise Exception(f"Variable '{exp.left.name}' used before declaration.")
        resolved_left = resolve_expression(exp.left, var_map)
        resolved_right = resolve_expression(exp.right, var_map)
        return CompoundAssignment(
            operator=exp.operator,
            left=resolved_left,
            right=resolved_right
        )
    elif isinstance(exp, Prefixop):
        if not isinstance(exp.operand,Variable):
            raise Exception("Invalid operand in prefix operation")
        if exp.operand.name not in var_map:
            raise Exception(f"Variable '{exp.operand.name}' used before declaration.")
        return Prefixop(
            operator=exp.operator,
            operand=resolve_expression(exp.operand, var_map)
        )
    elif isinstance(exp, Postfixop):
        if not isinstance(exp.operand,Variable):
            raise Exception("Invalid operand in postfix operation")
        if exp.operand.name not in var_map:
            raise Exception(f"Variable '{exp.operand.name}' used before declaration.")
        return Postfixop(
            operator=exp.operator,
            operand=resolve_expression(exp.operand, var_map)
        )
    elif isinstance(exp, ConditionalExpression):
        resolved_condition = resolve_expression(exp.condition, var_map)
        resolved_true = resolve_expression(exp.true_expr, var_map)
        resolved_false = resolve_expression(exp.false_expr, var_map)
        return ConditionalExpression(
            condition=resolved_condition,
            true_expr=resolved_true,
            false_expr=resolved_false
        )
    else:
        raise Exception(f"Unknown expression type: {exp}")

def resolve_declaration(decl: Declaration, var_map: dict) -> Declaration:
    if decl.name in var_map:
        raise Exception(f"Variable '{decl.name}' already declared.")
    temp_name = generate_temp_var(decl.name)
    var_map[decl.name] = temp_name

    new_initializer = None
    if decl.initializer is not None:
        new_initializer = resolve_expression(decl.initializer, var_map)
    
    return Declaration(name=temp_name, initializer=new_initializer)

def resolve_statement(stmt: Statement, var_map: dict) -> Statement:
    if isinstance(stmt, Return):
        new_expr = resolve_expression(stmt.exp, var_map)
        return Return(exp=new_expr)
    elif isinstance(stmt, ExpressionStatement):
        new_expr = resolve_expression(stmt.exp, var_map)
        return ExpressionStatement(exp=new_expr)
    elif isinstance(stmt, Null):
        return stmt
    elif isinstance(stmt, If):
        resolved_condition = resolve_expression(stmt.condition, var_map)
        resolved_then = resolve_statement(stmt.then_branch, var_map)
        resolved_else = None
        if stmt.else_branch is not None:
            resolved_else = resolve_statement(stmt.else_branch, var_map)
        return If(condition=resolved_condition, then_branch=resolved_then, else_branch=resolved_else)
    elif isinstance(stmt, Goto):
        return stmt
    elif isinstance(stmt, GotoLabel):
        resolved_stmt = resolve_statement(stmt.statement, var_map)
        return GotoLabel(name=stmt.name, statement=resolved_stmt)
    else:
        raise Exception(f"Unknown statement type: {stmt}")

def resolve_block_item(item: typing.Union[BlockItemStatement, BlockItemDeclaration], var_map: dict) -> typing.Union[BlockItemStatement, BlockItemDeclaration]:
    if isinstance(item, BlockItemDeclaration):
        new_decl = resolve_declaration(item.declaration, var_map)
        return BlockItemDeclaration(declaration=new_decl)
    elif isinstance(item, BlockItemStatement):
        new_stmt = resolve_statement(item.statement, var_map)
        return BlockItemStatement(statement=new_stmt)
    else:
        raise Exception(f"Unknown block item type: {item}")
    
def resolve_function(func: Function) -> Function:
    var_map = {}
    new_body = []
    for item in func.body:
        new_item = resolve_block_item(item, var_map)
        new_body.append(new_item)
    return Function(name=func.name, body=new_body)

def resolve_program(prog: Program) -> Program:
    # prog.functions is a single Function, not a list
    new_func = resolve_function(prog.functions)
    return Program(functions=new_func)

def validate_ast(prog: Program) -> Program:
    """
    Args:
        prog (program): The AST to validate
        
    Raises:
        Exception: If semantic validation fails
    """
    resolved_prog = resolve_program(prog)
    return resolved_prog