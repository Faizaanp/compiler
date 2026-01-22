"""
This modeule perform label resolution.
"""
from parser import Program, Function, BlockItem, BlockItemStatement, BlockItemDeclaration
from parser import Statement, GotoLabel, Goto, Return, ExpressionStatement, Null, If

def resolve_labels_in_statement(statement: Statement, label_set: set, goto_list: list):
    if isinstance(statement, GotoLabel):
        if statement.name in label_set:
            raise Exception(f"Duplicate label definition: {statement.name}")
        label_set.add(statement.name)
        resolve_labels_in_statement(statement.statement, label_set, goto_list)
    elif isinstance(statement, Goto):
        goto_list.append(statement.label)
    elif isinstance(statement, If):
        resolve_labels_in_statement(statement.then_branch, label_set, goto_list)
        if statement.else_branch:
            resolve_labels_in_statement(statement.else_branch, label_set, goto_list)
    elif isinstance(statement, (ExpressionStatement, Return, Null)):
        pass
    else:
        raise Exception(f"Unknown statement type: {statement}")

def resolve_labels_in_function(func: Function) -> Function:
    label_set = set()
    goto_list = []
    new_body = []
    for item in func.body:
        if isinstance(item, BlockItemStatement):
            resolve_labels_in_statement(item.statement, label_set, goto_list)
            new_body.append(item)
        elif isinstance(item, BlockItemDeclaration):
            new_body.append(item)
        else:
            raise Exception(f"Unknown block item type: {item}")
    
    for goto_label in goto_list:
        if goto_label not in label_set:
            raise Exception(f"Undefined label referenced: {goto_label}")
    
    return Function(name=func.name, body=new_body)

def resolve_labels_in_program(prog: Program) -> Program:
    resolved_func = resolve_labels_in_function(prog.functions)
    return Program(functions=resolved_func)

