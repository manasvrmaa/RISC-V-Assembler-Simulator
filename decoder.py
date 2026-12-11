from isa import R_TYPE, I_TYPE, S_TYPE, B_TYPE, U_TYPE, J_TYPE

# This is converting binary to integer
def bin2int(b):
    if b[0]=='1':
        return int(b,2)-(1<<len(b))
    return int(b,2)

#All types

def decode_r(inst):
    b={"type":"R","funct7":inst[0:7],"rs2":int(inst[7:12],2),"rs1":int(inst[12:17],2),"funct3":inst[17:20],
       "rd":int(inst[20:25],2),"opcode":inst[25:32]
    }
    return b

def decode_i(inst):
    b={"type":"I","imm":bin2int(inst[0:12]),"rs1":int(inst[12:17],2),"funct3":inst[17:20],
       "rd":int(inst[20:25],2),"opcode":inst[25:32]
    }
    return b

def decode_s(inst):
    imm=(inst[0:7]+inst[20:25])
    b={"type":"S","imm":bin2int(imm),"rs2":int(inst[7:12],2),"rs1":int(inst[12:17],2),"funct3":inst[17:20],
       "opcode":inst[25:32]
    }
    return b

def decode_b(inst):
    imm=(inst[0]+inst[24]+inst[1:7]+inst[20:24]+"0")
    b={"type":"B","imm":bin2int(imm),"rs2":int(inst[7:12],2),"rs1":int(inst[12:17],2),"funct3":inst[17:20],
       "opcode":inst[25:32]
    }
    return b

def decode_u(inst):
    imm = inst[0:20] + "000000000000"
    b={"type":"U","imm":bin2int(imm),"rd":int(inst[20:25],2),"opcode":inst[25:32]}
    return b

def decode_j(inst):
    imm = inst[0]+inst[12:20]+inst[11]+inst[1:11]+"0"
    b={"type":"J","imm":bin2int(imm),"rd":int(inst[20:25],2),"opcode":inst[25:32]}
    return b



# Identifying the istruction in each type



def identify_r(d):
    for ins,info in R_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"]==info["funct3"] and d["funct7"]==info["funct7"]:
            return ins
    return "unknown"

def identify_i(d):
    for ins, info in I_TYPE.items():
        if d["opcode"] == info["opcode"] and d["funct3"] == info["funct3"]:
            return ins
    return "unknown"

def identify_s(d):
    for ins, info in S_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"] == info["funct3"]:
            return ins
    return "unknown"

def identify_b(d):
    for ins, info in B_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"] == info["funct3"]:
            return ins
    return "unknown"

def identify_u(d):
    for ins, info in U_TYPE.items():
        if d["opcode"] == info["opcode"]:
            return ins
    return "unknown"

def identify_j(d):
    for ins, info in J_TYPE.items():
        if d["opcode"] == info["opcode"]:
            return ins
    return "unknown"


# Main decoding work


def decode(inst):
    opcode=inst[25:32]

    if opcode=="0110011":
        d=decode_r(inst)
        d["name"]=identify_r(d)
        return d
    
    elif opcode in ["0010011", "0000011", "1100111"]:
        d=decode_i(inst)
        d["name"]=identify_i(d)
        return d
    
    elif opcode=="0100011":
        d=decode_s(inst)
        d["name"]=identify_s(d)
        return d
    
    elif opcode=="1100011":
        d=decode_b(inst)
        d["name"]=identify_b(d)
        return d
    
    elif opcode in ["0110111","0010111"]:
        d=decode_u(inst)
        d["name"]=identify_u(d)
        return d
    
    elif opcode=="1101111":
        d=decode_j(inst)
        d["name"]=identify_j(d)
        return d
    return {"type":"unknown"}
