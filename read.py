import sys
from decoder import decode
from executor import execute
from state import State
from output import print_state, print_memory
MAX_INSTRUCTIONS = 64
def is_valid_binary_line(line):
    return len(line) == 32 and all(ch in "01" for ch in line)
def load_instructions(path):
    instructions = []
    with open(path, "r") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.strip()
            if line == "":
                continue
            if not is_valid_binary_line(line):
                raise ValueError(f"Line {line_no}: '{line}' is not a valid 32-bit binary string.")
            instructions.append(line)
            if len(instructions) > MAX_INSTRUCTIONS:
                raise ValueError(f"Line {line_no}: program exceeds {MAX_INSTRUCTIONS} instructions (program memory is only 256 bytes).")
    if not instructions:
        raise ValueError("input file contains no valid instructions.")
    return instructions
def run_simulator(input_file, output_file):
    instructions = load_instructions(input_file)
    state = State()
    try:
        out_f = open(output_file, "w")
    except OSError:
        raise OSError(f"cannot open output file '{output_file}'.")
    with out_f:
        while True:
            pc_index = state.pc // 4
            if pc_index < 0 or pc_index >= len(instructions):
                raise ValueError(f"PC=0x{state.pc:08X} is outside loaded instruction range.")
            inst_bits = instructions[pc_index]
            decoded = decode(inst_bits)
            if decoded.get("type") == "unknown":
                raise ValueError(f"unknown instruction at PC=0x{state.pc:08X}, binary: {inst_bits}")
            if decoded.get("name") == "unknown":
                raise ValueError(f"unrecognised {decoded['type']}-type instruction at PC=0x{state.pc:08X}, binary: {inst_bits}")
            halt = execute(decoded, state)
            print_state(state, out_f)
            if halt:
                print_memory(state, out_f)
                break
def main():
    if len(sys.argv) != 3:
        print("Usage: python main.py <input_binary.txt> <output_trace.txt>", file=sys.stderr)
        sys.exit(1)
    try:
        run_simulator(sys.argv[1], sys.argv[2])
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
if __name__ == "__main__":
    main()
