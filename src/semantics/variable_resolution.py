"""
This modeule perform variable resolution and semantic analysis with scopping.
"""

import typing

from parser import (
    Program, Function, BlockItemStatement, BlockItemDeclaration, Declaration,
    Statement, Return, ExpressionStatement, Null,
    Expression, Constant, Variable, UnaryExpression, BinaryExpression, Assignment, CompoundAssignment, Prefixop, Postfixop,
    If, ConditionalExpression, Goto, GotoLabel, Compound, Block,
    While, DoWhile, For, Break, Continue, InitDecl, InitExp,
    Switch, Case, Default
)

temp_var_counter = 0

def generate_temp_var(original_name: str) -> str:
    global temp_var_counter
    temp_var_name = f"{original_name}.{temp_var_counter}"
    temp_var_counter += 1
    return temp_var_name

def copy_var_map(var_map: dict) -> dict:
    #mark all var as not from current scope
    new_map = {}
    for key, (unique_name, _) in var_map.items():
        new_map[key] = (unique_name, False)
    return new_map

def resolve_expression(exp: Expression, var_map: dict) -> Expression:
    if isinstance(exp, Constant):
        return exp
    elif isinstance(exp, Variable):
        if exp.name not in var_map:
            raise Exception(f"Variable '{exp.name}' used before declaration.")
        unique_name, _ = var_map[exp.name]  
        return Variable(name=unique_name)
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
        unique_name, _ = var_map[exp.left.name]
        return Assignment(
            left=Variable(name=unique_name),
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
        _, from_current_scope = var_map[decl.name]
        if from_current_scope:
            raise Exception(f"Variable '{decl.name}' redeclared in the same scope.")
        else:
            pass
    temp_name = generate_temp_var(decl.name)
    var_map[decl.name] = (temp_name, True)

    new_initializer = None
    if decl.initializer is not None:
        new_initializer = resolve_expression(decl.initializer, var_map)
    
    return Declaration(name=temp_name, initializer=new_initializer)

def resolve_block(block: Block, var_map: dict) -> Block:
    resolved_items = []
    for item in block.items:
        resolved_item = resolve_block_item(item, var_map)
        resolved_items.append(resolved_item)
    return Block(items=resolved_items)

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
    elif isinstance(stmt, Compound):
        new_var_map = copy_var_map(var_map)
        resolved_block = resolve_block(stmt.items, new_var_map)
        return Compound(items=resolved_block)
    elif isinstance(stmt, While):
        resolved_condition = resolve_expression(stmt.condition, var_map)
        resolved_body = resolve_statement(stmt.body, var_map)
        return While(condition=resolved_condition, body=resolved_body, label=stmt.label)
    elif isinstance(stmt, DoWhile):
        resolved_body = resolve_statement(stmt.body, var_map)
        resolved_condition = resolve_expression(stmt.condition, var_map)
        return DoWhile(body=resolved_body, condition=resolved_condition, label=stmt.label)
    elif isinstance(stmt, For):
        new_var_map = copy_var_map(var_map)
        resolved_init = None
        if isinstance(stmt.init, InitDecl):
            resolved_decl = resolve_declaration(stmt.init.declaration, new_var_map)
            resolved_init = InitDecl(declaration=resolved_decl)
        elif isinstance(stmt.init, InitExp):
            if stmt.init.expression is not None:
                resolved_exp = resolve_expression(stmt.init.expression, new_var_map)
                resolved_init = InitExp(expression=resolved_exp)
            else:
                resolved_init = InitExp(expression=None)
        resolved_condition = None
        if stmt.condition is not None:
            resolved_condition = resolve_expression(stmt.condition, new_var_map)
        resolved_post = None
        if stmt.post is not None:
            resolved_post = resolve_expression(stmt.post, new_var_map)
        resolved_body = resolve_statement(stmt.body, new_var_map)
        return For(init=resolved_init, condition=resolved_condition, post=resolved_post, 
                   body=resolved_body, label=stmt.label)
    elif isinstance(stmt, Break):
        return Break(label=stmt.label)
    elif isinstance(stmt, Continue):
        return Continue(label=stmt.label)
    elif isinstance(stmt, Switch):
        resolved_expression = resolve_expression(stmt.expression, var_map)
        resolved_body = resolve_statement(stmt.body, var_map)
        return Switch(expression=resolved_expression, body=resolved_body, label=stmt.label)
    elif isinstance(stmt, Case):
        resolved_statement = resolve_statement(stmt.statement, var_map)
        return Case(value=stmt.value, statement=resolved_statement)
    elif isinstance(stmt, Default):
        resolved_statement = resolve_statement(stmt.statement, var_map)
        return Default(statement=resolved_statement)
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
    resolved_block = resolve_block(func.body, var_map)
    return Function(name=func.name, body=resolved_block)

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