"""A stack-based virtual machine with a small bytecode instruction set."""

from .vm import VMError, VirtualMachine

__version__ = "0.1.0"

__all__ = ["VMError", "VirtualMachine"]
