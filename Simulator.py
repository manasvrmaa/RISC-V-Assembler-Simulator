import sys

R_TYPE = {
 "add":{"opcode":"0110011","funct3":"000","funct7":"0000000"},
 "sub":{"opcode":"0110011","funct3":"000","funct7":"0100000"},
 "slt":{"opcode":"0110011","funct3":"010","funct7":"0000000"},
 "sltu":{"opcode":"0110011","funct3":"011","funct7":"0000000"},
 "xor":{"opcode":"0110011","funct3":"100","funct7":"0000000"},
 "sll":{"opcode":"0110011","funct3":"001","funct7":"0000000"},
 "srl":{"opcode":"0110011","funct3":"101","funct7":"0000000"},
 "or":{"opcode":"0110011","funct3":"110","funct7":"0000000"},
 "and":{"opcode":"0110011","funct3":"111","funct7":"0000000"}
}

I_TYPE = {
 "lw":{"opcode":"0000011","funct3":"010"},
 "addi":{"opcode":"0010011","funct3":"000"},
 "sltiu":{"opcode":"0010011","funct3":"011"},
 "jalr":{"opcode":"1100111","funct3":"000"}
}

S_TYPE={"sw":{"opcode":"0100011","funct3":"010"}}

B_TYPE={
 "beq":{"opcode":"1100011","funct3":"000"},
 "bne":{"opcode":"1100011","funct3":"001"},
 "blt":{"opcode":"1100011","funct3":"100"},
 "bge":{"opcode":"1100011","funct3":"101"},
 "bltu":{"opcode":"1100011","funct3":"110"},
 "bgeu":{"opcode":"1100011","funct3":"111"}
}

U_TYPE={
 "lui":{"opcode":"0110111"},
 "auipc":{"opcode":"0010111"}
}

J_TYPE={"jal":{"opcode":"1101111"}}


def bin2int(b):
    if b[0]=='1':
        return int(b,2)-(1<<len(b))
    return int(b,2)


def decode_r(inst):
    return {"type":"R","funct7":inst[0:7],"rs2":int(inst[7:12],2),"rs1":int(inst[12:17],2),
            "funct3":inst[17:20],"rd":int(inst[20:25],2),"opcode":inst[25:32]}

def decode_i(inst):
    return {"type":"I","imm":bin2int(inst[0:12]),"rs1":int(inst[12:17],2),
            "funct3":inst[17:20],"rd":int(inst[20:25],2),"opcode":inst[25:32]}

def decode_s(inst):
    imm=(inst[0:7]+inst[20:25])
    return {"type":"S","imm":bin2int(imm),"rs2":int(inst[7:12],2),
            "rs1":int(inst[12:17],2),"funct3":inst[17:20],"opcode":inst[25:32]}

def decode_b(inst):
    imm=(inst[0]+inst[24]+inst[1:7]+inst[20:24]+"0")
    return {"type":"B","imm":bin2int(imm),"rs2":int(inst[7:12],2),
            "rs1":int(inst[12:17],2),"funct3":inst[17:20],"opcode":inst[25:32]}

def decode_u(inst):
    imm = inst[0:20] + "000000000000"
    return {"type":"U","imm":bin2int(imm),"rd":int(inst[20:25],2),"opcode":inst[25:32]}

def decode_j(inst):
    imm = inst[0]+inst[12:20]+inst[11]+inst[1:11]+"0"
    return {"type":"J","imm":bin2int(imm),"rd":int(inst[20:25],2),"opcode":inst[25:32]}


def identify_r(d):
    for ins,info in R_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"]==info["funct3"] and d["funct7"]==info["funct7"]:
            return ins
    return "unknown"

def identify_i(d):
    for ins,info in I_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"]==info["funct3"]:
            return ins
    return "unknown"

def identify_s(d):
    for ins,info in S_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"]==info["funct3"]:
            return ins
    return "unknown"

def identify_b(d):
    for ins,info in B_TYPE.items():
        if d["opcode"]==info["opcode"] and d["funct3"]==info["funct3"]:
            return ins
    return "unknown"

def identify_u(d):
    for ins,info in U_TYPE.items():
        if d["opcode"]==info["opcode"]:
            return ins
    return "unknown"

def identify_j(d):
    for ins,info in J_TYPE.items():
        if d["opcode"]==info["opcode"]:
            return ins
    return "unknown"


def decode(inst):
    opcode=inst[25:32]

    if opcode=="0110011":
        d=decode_r(inst); d["name"]=identify_r(d); return d
    elif opcode in ["0010011","0000011","1100111"]:
        d=decode_i(inst); d["name"]=identify_i(d); return d
    elif opcode=="0100011":
        d=decode_s(inst); d["name"]=identify_s(d); return d
    elif opcode=="1100011":
        d=decode_b(inst); d["name"]=identify_b(d); return d
    elif opcode in ["0110111","0010111"]:
        d=decode_u(inst); d["name"]=identify_u(d); return d
    elif opcode=="1101111":
        d=decode_j(inst); d["name"]=identify_j(d); return d

    return {"type":"unknown"}


base_mem=0x00010000

def execute(inst,state):
    t=inst["type"]

    if t=="R":
        rd=inst["rd"]; rs1=inst["rs1"]; rs2=inst["rs2"]

        if inst["funct3"]=="000":
            if inst["funct7"]=="0000000":
                state.reg[rd]=(state.reg[rs1]+state.reg[rs2])%(2**32)
            else:
                state.reg[rd]=(state.reg[rs1]-state.reg[rs2])%(2**32)

        elif inst["funct3"]=="010":
            a=state.reg[rs1]; b=state.reg[rs2]
            if a>=2**31: a-=2**32
            if b>=2**31: b-=2**32
            state.reg[rd]=1 if a<b else 0

        elif inst["funct3"]=="011":
            a=state.reg[rs1]%(2**32); b=state.reg[rs2]%(2**32)
            state.reg[rd]=1 if a<b else 0

        elif inst["funct3"]=="100":
            state.reg[rd]=(state.reg[rs1]^state.reg[rs2])%(2**32)

        elif inst["funct3"]=="001":
            state.reg[rd]=(state.reg[rs1]<<(state.reg[rs2]%32))%(2**32)

        elif inst["funct3"]=="101":
            state.reg[rd]=(state.reg[rs1]%(2**32))>>(state.reg[rs2]%32)

        elif inst["funct3"]=="110":
            state.reg[rd]=(state.reg[rs1]|state.reg[rs2])%(2**32)

        elif inst["funct3"]=="111":
            state.reg[rd]=(state.reg[rs1]&state.reg[rs2])%(2**32)

        state.pc+=4

    elif t=="I" and inst["name"]=="lw":
        rd=inst["rd"]; rs1=inst["rs1"]; imm=inst["imm"]
        pos=state.reg[rs1]+imm
        idx=(pos-base_mem)//4
        state.reg[rd]=state.mem[idx]%(2**32)
        state.pc+=4

    elif t=="I":
        rd=inst["rd"]; rs1=inst["rs1"]; imm=inst["imm"]

        if inst["name"]=="jalr":
            state.reg[rd]=(state.pc+4)%(2**32)
            targ=state.reg[rs1]+imm
            state.pc=(targ-(targ%2))%(2**32)
            return False

        elif inst["funct3"]=="000":
            state.reg[rd]=(state.reg[rs1]+imm)%(2**32)

        elif inst["funct3"]=="011":
            a=state.reg[rs1]%(2**32); b=imm%(2**32)
            state.reg[rd]=1 if a<b else 0

        state.pc+=4


    elif t=="S":
        pos=state.reg[inst["rs1"]]+inst["imm"]
        idx=(pos-base_mem)//4
        state.mem[idx]=state.reg[inst["rs2"]]%(2**32)
        state.pc+=4


    elif t=="B":
        rs1=inst["rs1"]; rs2=inst["rs2"]; imm=inst["imm"]

        if inst["funct3"]=="000":
            if state.reg[rs1]==state.reg[rs2]:
                if rs1==0 and rs2==0 and imm==0: return True
                state.pc+=imm
            else: state.pc+=4

        elif inst["funct3"]=="001":
            state.pc+=imm if state.reg[rs1]!=state.reg[rs2] else 4

        elif inst["funct3"]=="100":
            a=state.reg[rs1]; b=state.reg[rs2]
            if a>=2**31: a-=2**32
            if b>=2**31: b-=2**32
            state.pc+=imm if a<b else 4

        elif inst["funct3"]=="101":
            a=state.reg[rs1]; b=state.reg[rs2]
            if a>=2**31: a-=2**32
            if b>=2**31: b-=2**32
            state.pc+=imm if a>=b else 4

        elif inst["funct3"]=="110":
            state.pc+=imm if state.reg[rs1]%(2**32)<state.reg[rs2]%(2**32) else 4

        elif inst["funct3"]=="111":
            state.pc+=imm if state.reg[rs1]%(2**32)>=state.reg[rs2]%(2**32) else 4


    elif t=="U":
        val=inst["imm"]
        if inst["name"]=="lui":
            state.reg[inst["rd"]]=val%(2**32)
        else:
            state.reg[inst["rd"]]=(state.pc+val)%(2**32)
        state.pc+=4


    elif t=="J":
        state.reg[inst["rd"]]=(state.pc+4)%(2**32)
        state.pc=(state.pc+inst["imm"])%(2**32)


    state.reg[0]=0
    return False


class State:
    def __init__(self):
        self.reg=[0]*32
        self.pc=0
        self.mem=[0]*32
        self.reg[2]=0x0000017C


def to_bin(x):
    return format(x & 0xffffffff,'032b')


def print_state(s,f):
    line=str(s.pc)
    for r in s.reg:
        line+=" "+to_bin(r)
    f.write(line+"\n")


def print_memory(s,f):
    base=0x00010000
    for i in range(32):
        f.write(hex(base+i*4)+":"+to_bin(s.mem[i])+"\n")


def load(file):
    arr=[]
    for l in open(file):
        l=l.strip()
        if l!="": arr.append(l)
    return arr


def run(inp,out):
    insts=load(inp)
    s=State()
    f=open(out,"w")

    while True:
        inst=decode(insts[s.pc//4])
        halt=execute(inst,s)
        print_state(s,f)
        if halt:
            print_memory(s,f)
            break

    f.close()


def main():
    inp=sys.argv[1]
    out=sys.argv[2]
    run(inp,out)


if __name__=="__main__":
    main()