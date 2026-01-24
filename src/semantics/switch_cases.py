"""
This module collects case and default labels for switch statements.
"""

from dataclasses import dataclass
import typing

from parser import (
    Switch, Case, Default, If, Compound,
    While, For, DoWhile,
    BlockItemStatement
)

@dataclass
class SwitchInfo:
    cases: list[tuple[int, str]]         
    default_label: typing.Optional[str]  
    end_label: str                       

_switch_label_counter = 0

def make_switch_label(prefix: str = "switch") -> str:
    global _switch_label_counter
    label = f"{prefix}_{_switch_label_counter}"
    _switch_label_counter += 1
    return label

def collect_cases_in_statement(stmt, switch_info: SwitchInfo, in_switch: bool):
    if isinstance(stmt, Case):
        if not in_switch:
            raise Exception("case label not inside switch")

        label = make_switch_label("case")
        switch_info.cases.append((stmt.value, label))
        collect_cases_in_statement(stmt.statement, switch_info, in_switch)
        return
    if isinstance(stmt, Default):
        if not in_switch:
            raise Exception("default label not inside switch")
        if switch_info.default_label is not None:
            raise Exception("multiple default labels in switch")
        switch_info.default_label = make_switch_label("default")
        collect_cases_in_statement(stmt.statement, switch_info, in_switch)
        return
    if isinstance(stmt, If):
        collect_cases_in_statement(stmt.then_branch, switch_info, in_switch)
        if stmt.else_branch:
            collect_cases_in_statement(stmt.else_branch, switch_info, in_switch)
        return
    if isinstance(stmt, Compound):
        for item in stmt.items.items:
            if isinstance(item, BlockItemStatement):
                collect_cases_in_statement(item.statement, switch_info, in_switch)
        return
    if isinstance(stmt, (While, For, DoWhile)):
        collect_cases_in_statement(stmt.body, switch_info, in_switch)
        return
    if isinstance(stmt, Switch):
        return
    return

def collect_switch_info(switch_stmt: Switch) -> SwitchInfo:

    end_label = f"break_{switch_stmt.label}"
    info = SwitchInfo(cases=[], default_label=None, end_label=end_label)

    collect_cases_in_statement(switch_stmt.body, info, in_switch=True)

    return info
