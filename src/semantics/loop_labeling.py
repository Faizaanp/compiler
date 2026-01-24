"""
This modeule perform label resolution for loops
"""

import typing
from parser import (
    Program, Function, Block, BlockItem, BlockItemStatement, BlockItemDeclaration,
    Statement, Break, Continue, While, DoWhile, For, If, Compound, Return, 
    ExpressionStatement, Null, Goto, GotoLabel, Switch, Case, Default
)

loop_counter = 0

def make_loop_label() -> str:
    global loop_counter
    label = f"loop{loop_counter}"
    loop_counter += 1
    return label

def label_statement(stmt: Statement, break_label: typing.Optional[str] = None, continue_label: typing.Optional[str] = None) -> Statement:    
    if isinstance(stmt, While):
        loop_label = make_loop_label()
        body = label_statement(stmt.body, loop_label, loop_label)
        return While(condition=stmt.condition, body=body, label=loop_label)
    
    elif isinstance(stmt, DoWhile):
        loop_label = make_loop_label()
        body = label_statement(stmt.body, loop_label, loop_label)
        return DoWhile(body=body, condition=stmt.condition, label=loop_label)
    
    elif isinstance(stmt, For):
        loop_label = make_loop_label()
        body = label_statement(stmt.body, loop_label, loop_label)
        return For(init=stmt.init, condition=stmt.condition, post=stmt.post, body=body, label=loop_label)
    
    elif isinstance(stmt, Break):
        if not break_label:
            raise Exception("break statement outside of loop")
        return Break(label=break_label)
    
    elif isinstance(stmt, Continue):
        if not continue_label:
            raise Exception("continue statement outside of loop")
        return Continue(label=continue_label)
    
    elif isinstance(stmt, If):
        then_branch = label_statement(stmt.then_branch, break_label, continue_label)
        else_branch = None
        if stmt.else_branch:
            else_branch = label_statement(stmt.else_branch, break_label, continue_label)
        return If(condition=stmt.condition, then_branch=then_branch, else_branch=else_branch)
    
    elif isinstance(stmt, Compound):
        labeled_block = label_block(stmt.items, break_label, continue_label)
        return Compound(items=labeled_block)
    
    elif isinstance(stmt, (Return, ExpressionStatement, Null, Goto)):
        return stmt
    
    elif isinstance(stmt, GotoLabel):
        labeled_statement = label_statement(stmt.statement, break_label, continue_label)
        return GotoLabel(name=stmt.name, statement=labeled_statement)
    
    elif isinstance(stmt, Switch):
        switch_label = make_loop_label() 
        body = label_statement(stmt.body, switch_label, continue_label)
        return Switch(expression=stmt.expression, body=body, label=switch_label)
    
    elif isinstance(stmt, Case):
        labeled_statement = label_statement(stmt.statement, break_label, continue_label)
        return Case(value=stmt.value, statement=labeled_statement)
    
    elif isinstance(stmt, Default):
        labeled_statement = label_statement(stmt.statement, break_label, continue_label)
        return Default(statement=labeled_statement)

    else:
        raise Exception(f"Unknown statement type: {type(stmt)}")

def label_block(block: Block, break_label: typing.Optional[str] = None, continue_label: typing.Optional[str] = None) -> Block:
    labeled_items = []
    for item in block.items:
        if isinstance(item, BlockItemStatement):
            labeled_stmt = label_statement(item.statement, break_label, continue_label)
            labeled_items.append(BlockItemStatement(statement=labeled_stmt))
        else: 
            labeled_items.append(item)
    return Block(items=labeled_items)

def label_function(func: Function) -> Function:
    labeled_body = label_block(func.body)
    return Function(name=func.name, body=labeled_body)

def label_loops(program: Program) -> Program:
    labeled_func = label_function(program.functions)
    return Program(functions=labeled_func)