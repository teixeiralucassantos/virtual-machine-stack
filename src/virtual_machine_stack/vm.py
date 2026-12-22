"""A stack-based virtual machine: PUSH/POP a value stack, ADD/SUB/
MUL/DIV the top two values, STORE/LOAD named variables, JMP/JZ for
control flow, and PRINT to collect output - a small but complete
enough instruction set to run real arithmetic and looping programs."""

from __future__ import annotations

from .instructions import ALL_OPCODES, OPCODES_WITH_OPERAND, Instruction

__all__ = ["VMError", "VirtualMachine"]


class VMError(RuntimeError):
    pass


class VirtualMachine:
    def __init__(self, max_steps: int = 1_000_000) -> None:
        # A hard step limit exists specifically so a buggy or
        # malicious program with an infinite loop (e.g. JMP back to
        # itself) fails loudly with a clear error instead of hanging
        # the process forever.
        self.max_steps = max_steps
        self.stack: list[float] = []
        self.variables: dict[str, float] = {}
        self.output: list[float] = []

    def _validate(self, program: list[Instruction]) -> None:
        for i, (opcode, operand) in enumerate(program):
            if opcode not in ALL_OPCODES:
                raise VMError(f"unknown opcode at {i}: {opcode!r}")
            has_operand = operand is not None
            needs_operand = opcode in OPCODES_WITH_OPERAND
            if has_operand != needs_operand:
                raise VMError(
                    f"instruction {i} ({opcode}) "
                    f"{'should not' if has_operand else 'must'} have an operand"
                )
            if opcode in ("JMP", "JZ") and not (0 <= operand < len(program)):
                raise VMError(f"instruction {i} ({opcode}) jumps out of bounds: {operand}")

    def _pop(self) -> float:
        if not self.stack:
            raise VMError("stack underflow: tried to pop from an empty stack")
        return self.stack.pop()

    def run(self, program: list[Instruction]) -> list[float]:
        self._validate(program)
        self.stack = []
        self.variables = {}
        self.output = []

        pc = 0
        steps = 0
        while pc < len(program):
            if steps >= self.max_steps:
                raise VMError(f"exceeded max_steps ({self.max_steps}) - possible infinite loop")
            steps += 1

            opcode, operand = program[pc]
            pc += 1  # default: advance to the next instruction; JMP/JZ override this below

            if opcode == "PUSH":
                self.stack.append(operand)
            elif opcode == "POP":
                self._pop()
            elif opcode == "ADD":
                b, a = self._pop(), self._pop()
                self.stack.append(a + b)
            elif opcode == "SUB":
                b, a = self._pop(), self._pop()
                self.stack.append(a - b)
            elif opcode == "MUL":
                b, a = self._pop(), self._pop()
                self.stack.append(a * b)
            elif opcode == "DIV":
                b, a = self._pop(), self._pop()
                if b == 0:
                    raise VMError("division by zero")
                self.stack.append(a / b)
            elif opcode == "DUP":
                if not self.stack:
                    raise VMError("stack underflow: tried to DUP an empty stack")
                self.stack.append(self.stack[-1])
            elif opcode == "SWAP":
                if len(self.stack) < 2:
                    raise VMError("stack underflow: SWAP needs at least 2 values")
                self.stack[-1], self.stack[-2] = self.stack[-2], self.stack[-1]
            elif opcode == "STORE":
                self.variables[operand] = self._pop()
            elif opcode == "LOAD":
                if operand not in self.variables:
                    raise VMError(f"undefined variable: {operand!r}")
                self.stack.append(self.variables[operand])
            elif opcode == "JMP":
                pc = operand
            elif opcode == "JZ":
                if self._pop() == 0:
                    pc = operand
            elif opcode == "PRINT":
                if not self.stack:
                    raise VMError("stack underflow: tried to PRINT an empty stack")
                self.output.append(self.stack[-1])
            elif opcode == "HALT":
                break

        return self.output
