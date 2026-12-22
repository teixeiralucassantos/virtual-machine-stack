# virtual-machine-stack

A stack-based virtual machine with a small bytecode instruction set
built from scratch: PUSH/POP a value stack, ADD/SUB/MUL/DIV the top
two values, STORE/LOAD named variables, JMP/JZ for control flow, and
PRINT to collect output - enough to run real arithmetic and looping
programs.

## Decisions worth knowing

- **A hard `max_steps` limit exists specifically so a buggy or
  malicious program with an infinite loop (a JMP back to itself, for
  example) fails loudly with a clear `VMError` instead of hanging
  the process forever.** Writing bytecode programs by hand makes an
  accidental infinite loop an easy mistake, and the demo's own first
  draft of a Fibonacci program hit exactly that failure mode - see
  below.
- **Every instruction is validated up front, before execution
  starts** - unknown opcodes, a missing or unexpected operand, and
  an out-of-bounds JMP/JZ target are all caught in one pass over the
  whole program, rather than failing confusingly mid-run on whichever
  line happens to execute first.
- **SUB and DIV pop in a fixed, documented order (`b` then `a`, so
  the computed result is `a - b` / `a / b`)** - getting this backwards
  is an easy and very easy-to-miss mistake in a stack machine, so
  `test_sub_preserves_operand_order` and
  `test_div_preserves_operand_order` exist specifically to pin the
  order down.

## Usage

```python
from virtual_machine_stack import VirtualMachine

vm = VirtualMachine()
program = [("PUSH", 3), ("PUSH", 4), ("ADD", None), ("PRINT", None)]
vm.run(program)  # [7]
```

## Tests

`pytest` (24 tests) plus an end-to-end demo: a real Fibonacci-sequence
program combining variables, arithmetic, and a JZ/JMP loop; a clean
`VMError` on division by zero; an intentionally infinite loop caught
by the step limit; and a DUP/SWAP-only calculator.

- `test_countdown_loop_using_jz_and_jmp` is the direct regression
  coverage for STORE/LOAD/arithmetic/JZ/JMP working together, not
  just each instruction in isolation.
- **A real bug was found and fixed while building the demo, not the
  library**: the Fibonacci program's first draft had an off-by-one
  jump target - `JZ` pointed at the `JMP` instruction instead of the
  `HALT` right after it, since the demo author had miscounted
  instruction indices by hand. The exit condition never actually
  exited, and the VM's own `max_steps` protection caught the
  resulting infinite loop immediately and loudly, exactly as that
  safeguard is meant to.

## Known limitations

- All values are `float`/`int` only - no strings, booleans, or
  composite data types, and no function-call mechanism (no CALL/RET).
- Programs are plain Python lists of `(opcode, operand)` tuples,
  written by hand or generated programmatically - there is no text
  assembly syntax or assembler to parse one from source text.
