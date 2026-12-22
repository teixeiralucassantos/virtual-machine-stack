import pytest

from virtual_machine_stack import VMError, VirtualMachine


class TestArithmetic:
    def test_add(self):
        vm = VirtualMachine()
        assert vm.run([("PUSH", 3), ("PUSH", 4), ("ADD", None), ("PRINT", None)]) == [7]

    def test_sub_preserves_operand_order(self):
        """SUB must compute a - b for a PUSH-a-then-b sequence, not
        b - a, or every subtraction-based program would silently
        get the wrong sign."""
        vm = VirtualMachine()
        assert vm.run([("PUSH", 10), ("PUSH", 3), ("SUB", None), ("PRINT", None)]) == [7]

    def test_mul(self):
        vm = VirtualMachine()
        assert vm.run([("PUSH", 6), ("PUSH", 7), ("MUL", None), ("PRINT", None)]) == [42]

    def test_div_preserves_operand_order(self):
        vm = VirtualMachine()
        assert vm.run([("PUSH", 20), ("PUSH", 4), ("DIV", None), ("PRINT", None)]) == [5]

    def test_division_by_zero_raises(self):
        vm = VirtualMachine()
        with pytest.raises(VMError):
            vm.run([("PUSH", 1), ("PUSH", 0), ("DIV", None)])

    def test_combined_expression(self):
        """(3 + 4) * 2 = 14"""
        vm = VirtualMachine()
        program = [
            ("PUSH", 3), ("PUSH", 4), ("ADD", None),
            ("PUSH", 2), ("MUL", None), ("PRINT", None),
        ]
        assert vm.run(program) == [14]


class TestStackOperations:
    def test_dup_duplicates_the_top_value(self):
        vm = VirtualMachine()
        assert vm.run([("PUSH", 5), ("DUP", None), ("ADD", None), ("PRINT", None)]) == [10]

    def test_swap_exchanges_the_top_two_values(self):
        vm = VirtualMachine()
        program = [("PUSH", 1), ("PUSH", 2), ("SWAP", None), ("SUB", None), ("PRINT", None)]
        assert vm.run(program) == [1]  # after swap, stack is [2, 1], so 2 - 1 = 1

    def test_pop_on_empty_stack_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("POP", None)])

    def test_dup_on_empty_stack_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("DUP", None)])

    def test_swap_with_fewer_than_two_values_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("PUSH", 1), ("SWAP", None)])

    def test_print_on_empty_stack_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("PRINT", None)])


class TestVariables:
    def test_store_then_load(self):
        vm = VirtualMachine()
        program = [("PUSH", 42), ("STORE", "x"), ("LOAD", "x"), ("PRINT", None)]
        assert vm.run(program) == [42]

    def test_loading_an_undefined_variable_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("LOAD", "undefined")])


class TestControlFlow:
    def test_jmp_skips_instructions(self):
        program = [
            ("JMP", 3),
            ("PUSH", 999),  # skipped
            ("PRINT", None),  # skipped
            ("PUSH", 1), ("PRINT", None),
        ]
        assert VirtualMachine().run(program) == [1]

    def test_jz_jumps_only_when_top_is_zero(self):
        program = [("PUSH", 0), ("JZ", 3), ("PUSH", 999), ("PUSH", 1), ("PRINT", None)]
        assert VirtualMachine().run(program) == [1]

    def test_jz_does_not_jump_when_top_is_nonzero(self):
        program = [("PUSH", 5), ("JZ", 4), ("PUSH", 1), ("PRINT", None), ("HALT", None)]
        assert VirtualMachine().run(program) == [1]

    def test_jump_out_of_bounds_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("JMP", 50)])

    def test_countdown_loop_using_jz_and_jmp(self):
        """A real looping program: counts down from 5 to 1, printing
        each value - exercises STORE/LOAD/arithmetic/JZ/JMP working
        together, not just each instruction in isolation."""
        program = [
            ("PUSH", 5), ("STORE", "i"),
            ("LOAD", "i"), ("PRINT", None),
            ("LOAD", "i"), ("PUSH", 1), ("SUB", None), ("STORE", "i"),
            ("LOAD", "i"), ("JZ", 11),
            ("JMP", 2),
            ("HALT", None),
        ]
        assert VirtualMachine().run(program) == [5, 4, 3, 2, 1]

    def test_halt_stops_execution_immediately(self):
        program = [("PUSH", 1), ("PRINT", None), ("HALT", None), ("PUSH", 999), ("PRINT", None)]
        assert VirtualMachine().run(program) == [1]


class TestValidation:
    def test_unknown_opcode_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("NOPE", None)])

    def test_missing_required_operand_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("PUSH", None)])

    def test_unexpected_operand_raises(self):
        with pytest.raises(VMError):
            VirtualMachine().run([("ADD", 5)])

    def test_exceeding_max_steps_raises_rather_than_hanging(self):
        with pytest.raises(VMError):
            VirtualMachine(max_steps=20).run([("PUSH", 1), ("JMP", 0)])
