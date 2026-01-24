"""
This modeule perform label resolution.
"""
from parser import Program, Function, Block, BlockItem, BlockItemStatement, BlockItemDeclaration
from parser import Statement, GotoLabel, Goto, Return, ExpressionStatement, Null, If, Compound
from parser import While, DoWhile, For, Break, Continue
from parser import Switch, Case, Default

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
    elif isinstance(statement, Compound):
        resolve_labels_in_block(statement.items, label_set, goto_list)
    elif isinstance(statement, While):
        resolve_labels_in_statement(statement.body, label_set, goto_list)
    elif isinstance(statement, DoWhile):
        resolve_labels_in_statement(statement.body, label_set, goto_list)
    elif isinstance(statement, For):
        resolve_labels_in_statement(statement.body, label_set, goto_list)
    elif isinstance(statement, (Break, Continue)):
        pass
    elif isinstance(statement, Switch):
        resolve_labels_in_statement(statement.body, label_set, goto_list)
    elif isinstance(statement, Case):
        resolve_labels_in_statement(statement.statement, label_set, goto_list)
    elif isinstance(statement, Default):
        resolve_labels_in_statement(statement.statement, label_set, goto_list)
    elif isinstance(statement, (ExpressionStatement, Return, Null)):
        pass
    else:
        raise Exception(f"Unknown statement type: {statement}")

def resolve_labels_in_block(block: Block, label_set: set, goto_list: list):
    """Resolve labels in a block"""
    for item in block.items:
        if isinstance(item, BlockItemStatement):
            resolve_labels_in_statement(item.statement, label_set, goto_list)
        elif isinstance(item, BlockItemDeclaration):
            pass

def resolve_labels_in_function(func: Function) -> Function:
    label_set = set()
    goto_list = []
    
    resolve_labels_in_block(func.body, label_set, goto_list)
    
    for goto_label in goto_list:
        if goto_label not in label_set:
            raise Exception(f"Undefined label referenced: {goto_label}")
    
    return func

def resolve_labels_in_program(prog: Program) -> Program:
    resolved_func = resolve_labels_in_function(prog.functions)
    return Program(functions=resolved_func)

