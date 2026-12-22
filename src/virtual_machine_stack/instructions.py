"""The VM's bytecode instruction set: each instruction is a
(opcode, operand) tuple, operand being None for opcodes that don't
need one."""

from __future__ import annotations

__all__ = ["Instruction", "OPCODES_WITH_OPERAND"]

Instruction = tuple[str, object]

# Every opcode the VM understands, and which ones carry an operand -
# used by the assembler-style helpers and by validation to catch a
# malformed instruction (wrong operand presence) before execution
# rather than failing confusingly mid-run.
OPCODES_WITH_OPERAND = frozenset({"PUSH", "STORE", "LOAD", "JMP", "JZ"})
OPCODES_WITHOUT_OPERAND = frozenset(
    {"POP", "ADD", "SUB", "MUL", "DIV", "DUP", "SWAP", "PRINT", "HALT"}
)
ALL_OPCODES = OPCODES_WITH_OPERAND | OPCODES_WITHOUT_OPERAND
