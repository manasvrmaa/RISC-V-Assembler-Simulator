class AssemblerError(Exception):
    # base error for whole assembler
    pass


class WrongInstruction(AssemblerError):

    def __init__(self , line_no , inst):
        msg = f"Line {line_no} : Invalid instruction '{inst}'"
        super().__init__(msg)


class WrongRegister(AssemblerError):

    def __init__(self , line_no , reg):
        msg = f"Line {line_no} : Invalid register '{reg}'"
        super().__init__(msg)


class ImmediateOutOfRange(AssemblerError):

    def __init__(self , line_no , value):
        msg = f"Line {line_no} : Immediate value out of range -> {value}"
        super().__init__(msg)


class NoVirtualHalt(AssemblerError):

    def __init__(self):
        msg = "Error : Virtual Halt (beq zero,zero,0) missing at end"
        super().__init__(msg)


class VirtualHaltWrongPlace(AssemblerError):

    def __init__(self , line_no):
        msg = f"Line {line_no} : Virtual Halt must be the last instruction"
        super().__init__(msg)