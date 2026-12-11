# RISC-V Assembler and Simulator

A Python-based RV32I assembler and instruction simulator developed as a four-person Computer Organisation coursework project at IIIT Delhi.

## Project structure
| File | Role |
|---|---|
| Assembler.py, assembler_core.py | Assembly workflow |
| parser.py | Instruction parsing |
| encode.py, isa.py | Instruction encoding and ISA definitions |
| errors.py | Error handling |
| Simulator.py | Simulation workflow |
| decoder.py, executor.py | Instruction decoding and execution |
| read.py, main.py | Input and entry-point modules |

## Design
The project is organised around parsing, instruction encoding, two-pass assembly and label handling, error handling, decoding and simulation.

## Usage and validation
Refer to the original project documentation for invocation arguments, supported instructions and test cases. The private source was not available for review during this README revision, so no new test or compatibility claims are made.

## Contributors
Collaborative coursework by four team members. GitHub commit history records contributions; retain the original contributor credits and document individual responsibilities before public release.
