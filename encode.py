from errors import AssemblerError

#Converting the unsigned numbers to binary according to given bits.
def u2bin(val, bits):
    actual = (1 << bits) - 1
    val = val & actual
    return bin(val)[2:].zfill(bits)

#Converting signed integer into binary 2's compliment.

def s2bin(val,bits,line_no,what):
    lowest_num=-(1<<(bits-1))                     #checking range
    highest_num=(1<<(bits-1))-1
    if val<lowest_num or val>highest_num:
        raise AsmError(line_no,f"{what} out of range for {bits}-bit signed: {val}")
    return u2bin(val,bits)

#Converting the register number into binary(5-bits).

def reg2bin(reg_num):
    return u2bin(reg_num,5)            #We need 5 bits for register.



#All types encoding.

def encode_r(funct7, rs2, rs1, funct3, rd, opcode):
    a=funct7+rs2+rs1+funct3+rd+opcode
    return a


def encode_s(imm12, rs2, rs1, funct3, opcode):
    up=imm12[:7]
    low=imm12[7:]
    b=up+rs2+rs1+funct3+low+opcode            # imm[11:5] rs2 rs1 funct3 imm[4:0] opcode
    return b
    
def encode_i(imm12, rs1, funct3, rd, opcode):
    c=imm12+rs1+funct3+rd+opcode
    return c

def encode_b(imm13, rs2, rs1, funct3, opcode):
    bit12 = imm13[0]                                                          #imm[12|10:5] ..... imm[4:1|11]
    bit10_5 = imm13[1:7]                                                     
    bit4_1 = imm13[7:11]
    bit11 = imm13[11]
    d=bit12+bit10_5+rs2+rs1+funct3+bit4_1+bit11+opcode
    return d

def encode_u(imm20, rd, opcode):
    e=imm20+rd+opcode
    return e

def encode_j(imm21, rd, opcode):
    bit20 = imm21[0]
    bit10_1 = imm21[10:20]
    bit11 = imm21[9]
    bit19_12 = imm21[1:9]
    f=bit20+bit10_1+bit11+bit19_12+rd+opcode
    return f


