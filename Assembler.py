import sys

#errors

class AssemblerError(Exception):
    pass


class AsmParseError(Exception):
    def __init__(self,line_no,msg):
        self.line_no=line_no
        self.msg=msg
        Exception.__init__(self,"Line "+str(line_no)+": "+msg)


#isa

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

REG={
"x0":0,"x1":1,"x2":2,"x3":3,"x4":4,"x5":5,"x6":6,"x7":7,
"x8":8,"x9":9,"x10":10,"x11":11,"x12":12,"x13":13,"x14":14,"x15":15,
"x16":16,"x17":17,"x18":18,"x19":19,"x20":20,"x21":21,"x22":22,"x23":23,
"x24":24,"x25":25,"x26":26,"x27":27,"x28":28,"x29":29,"x30":30,"x31":31,
"zero":0,"ra":1,"sp":2,"gp":3,"tp":4,
"t0":5,"t1":6,"t2":7,
"s0":8,"fp":8,"s1":9,
"a0":10,"a1":11,"a2":12,"a3":13,"a4":14,"a5":15,"a6":16,"a7":17,
"s2":18,"s3":19,"s4":20,"s5":21,"s6":22,"s7":23,"s8":24,
"s9":25,"s10":26,"s11":27,
"t3":28,"t4":29,"t5":30,"t6":31
}



#encode

def u2bin(val , bits):
    mask = (1 << bits) - 1
    value = val & mask
    b = bin(value)
    b = b[2:]

    if len(b) < bits:
        b = "0"*(bits-len(b)) + b
    return b



def s2bin(val , bits , line_no , what):
    lowest = -(1 << (bits-1))
    highest = (1 << (bits-1)) - 1

    if val < lowest or val > highest:
        raise AsmParseError(line_no , what + " out of range")

    result = u2bin(val , bits)
    return result



def reg2bin(reg_num):
    bits = 5
    result = u2bin(reg_num , bits)
    return result


def encode_r(funct7 , rs2 , rs1 , funct3 , rd , opcode):
    part1 = funct7
    part2 = rs2
    part3 = rs1
    part4 = funct3
    part5 = rd
    part6 = opcode
    binary = part1 + part2 + part3 + part4 + part5 + part6
    return binary



def encode_i(imm12 , rs1 , funct3 , rd , opcode):
    part1 = imm12
    part2 = rs1
    part3 = funct3
    part4 = rd
    part5 = opcode
    binary = part1 + part2 + part3 + part4 + part5
    return binary



def encode_s(imm12 , rs2 , rs1 , funct3 , opcode):
    upper = imm12[:7]
    lower = imm12[7:]
    part1 = upper
    part2 = rs2
    part3 = rs1
    part4 = funct3
    part5 = lower
    part6 = opcode
    binary = part1 + part2 + part3 + part4 + part5 + part6
    return binary



def encode_b(imm13 , rs2 , rs1 , funct3 , opcode):
    bit12=imm13[0]
    bit10_5=imm13[1:7]
    bit4_1=imm13[7:11]
    bit11=imm13[11]
    part1=bit12
    part2=bit10_5
    part3=rs2
    part4=rs1
    part5=funct3
    part6=bit4_1
    part7=bit11
    part8=opcode
    binary=part1+part2+part3 +part4+part5+part6+part7+part8
    return binary



def encode_u(imm20 , rd , opcode):
    part1=imm20
    part2=rd
    part3=opcode
    binary=part1+part2+part3
    return binary



def encode_j(imm21 , rd , opcode):
    bit20 = imm21[0]
    bit10_1 = imm21[10:20]
    bit11 = imm21[9]
    bit19_12 = imm21[1:9]
    part1 = bit20
    part2 = bit10_1
    part3 = bit11
    part4 = bit19_12
    part5 = rd
    part6 = opcode
    binary = part1 + part2 + part3 + part4 + part5 + part6
    return binary


#parser

def strip_comment(line):
    if "//" in line:
        line=line.split("//")[0]

    if "#" in line:
        line=line.split("#")[0]
    return line



def split_label(line,line_no):
    if ":" in line:
        p=line.split(":",1)
        label=p[0].strip()
        if label=="":
            raise AsmParseError(line_no,"bad label")

        rest=p[1].strip()
        return label,rest
    return None,line



def parse_instruction(text,line_no):
    text=text.strip()
    if text=="":
        raise AsmParseError(line_no,"missing instruction")

    parts=text.split()
    op=parts[0]
    args=[]
    if len(parts)>1:
        rest=" ".join(parts[1:])
        rest=rest.replace(" ","")
        args=rest.split(",")

    return op,args



def parse_line(line,line_no):
    raw=line.rstrip("\n")
    cleaned=strip_comment(raw).strip()

    if cleaned=="":
        return None

    label,rest=split_label(cleaned,line_no)
    if label!=None and rest=="":
        return {"type":"label_only","label":label,"line_no":line_no,"raw":raw}

    if label!=None:
        instr=rest
    else:
        instr=cleaned
    op,args=parse_instruction(instr,line_no)

    return {"type":"instruction","label":label,"op":op,"args":args,"line_no":line_no,"raw":raw}



def parse_file(path):
    out=[]
    f=open(path)
    n=1

    for line in f:
        p=parse_line(line,n)
        if p!=None:
            out.append(p)
        n+=1
    f.close()
    return out



#assembler core
def parse_imm(token , line_no):
    if token == "":
        raise AsmParseError(line_no , "there is no imm value")

    try:
        if token.startswith("0x") or token.startswith("0X"):
            value = int(token , 16)
        else:
            value = int(token)
        return value

    except:
        raise AsmParseError(line_no , "wrong value of immediate : " + token)


def get_reg(token , line_no):
    if token in REG:
        value = REG[token]
        return value

    else:
        raise AsmParseError(line_no , "wrong register is written")

def pass1(lines):
    pc = 0
    labels = {}
    operations = []
    line_no = 1

    for line in lines:
        data = parse_line(line , line_no)
        if data == None:
            line_no = line_no + 1
            continue

        label = data["label"]
        if label != None:
            if label in labels:
                raise AsmParseError(line_no , "there is already a same label name above")
            labels[label] = pc


        if data["type"] == "instruction":
            data["pc"] = pc
            operations.append(data)
            pc = pc + 4
        line_no = line_no + 1
    return labels , operations

def ensure_virtual_halt(operations):
    if len(operations) == 0:
        raise AsmParseError(1 , "there is no virtual halt")


    last = operations[-1]
    if last["op"] != "beq":
        raise AsmParseError(last["line_no"] , "there is no Virtual Halt at end")
    
    args = last["args"]
    if len(args) != 3:
        raise AsmParseError(last["line_no"] , "there is no Virtual Halt at end")
    if args[0] != "zero" or args[1] != "zero":
        raise AsmParseError(last["line_no"] , "there is no Virtual Halt at end")
    imm_val = parse_imm(args[2], last["line_no"])
    if imm_val != 0:
        raise AsmParseError(last["line_no"] , "there is no Virtual Halt at end")

    for inst in operations:
        if inst == last:
            continue
        if inst["op"] == "beq":
            a = inst["args"]
            if a == ["zero","zero","0"] or a == ["zero","zero","0x00000000"]:
                raise AsmParseError(inst["line_no"] , "virtual halt should be last")


def encode_one(instruction , labels):
    op = instruction["op"]
    args = instruction["args"]
    line_no = instruction["line_no"]
    pc = instruction["pc"]

    if op in R_TYPE:
        if len(args)!=3:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd = reg2bin(get_reg(args[0],line_no))
        rs1 = reg2bin(get_reg(args[1],line_no))
        rs2 = reg2bin(get_reg(args[2],line_no))

        funct7 = R_TYPE[op]["funct7"]
        funct3 = R_TYPE[op]["funct3"]
        opcode = R_TYPE[op]["opcode"]

        return encode_r(funct7,rs2,rs1,funct3,rd,opcode)


    if op in I_TYPE and op!="lw":
        if len(args) != 3:
            raise AsmParseError(line_no , "wrong number of arguments")

        rd = reg2bin(get_reg(args[0], line_no))
        rs1 = reg2bin(get_reg(args[1], line_no))

        imm_val = parse_imm(args[2], line_no)
        imm_bin = s2bin(imm_val , 12 , line_no , "imm")

        funct3 = I_TYPE[op]["funct3"]
        opcode = I_TYPE[op]["opcode"]

        return encode_i(imm_bin, rs1 , funct3 , rd , opcode)


    if op=="lw":
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd = reg2bin(get_reg(args[0],line_no))
        mem = args[1]

        if "(" not in mem or ")" not in mem:
            raise AsmParseError(line_no,"wrong lw format")

        imm_part = mem.split("(")[0]
        reg_part = mem.split("(")[1].replace(")","")

        rs1 = reg2bin(get_reg(reg_part,line_no))
        imm_val = parse_imm(imm_part,line_no)
        imm_bin = s2bin(imm_val,12,line_no,"imm")

        funct3 = I_TYPE["lw"]["funct3"]
        opcode = I_TYPE["lw"]["opcode"]

        return encode_i(imm_bin,rs1,funct3,rd,opcode)

    if op == "sw":
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rs2 = reg2bin(get_reg(args[0],line_no))
        mem = args[1]

        if "(" not in mem or ")" not in mem:
            raise AsmParseError(line_no , "wrong sw format")

        imm_part = mem.split("(")[0]
        reg_part = mem.split("(")[1].replace(")","")

        rs1 = reg2bin(get_reg(reg_part , line_no))
        imm_val = parse_imm(imm_part , line_no)
        imm_bin = s2bin(imm_val , 12 , line_no , "imm")

        funct3 = S_TYPE["sw"]["funct3"]
        opcode = S_TYPE["sw"]["opcode"]

        return encode_s(imm_bin , rs2 , rs1 , funct3 , opcode)


    if op in B_TYPE:
        if len(args)!=3:
            raise AsmParseError(line_no,"wrong number of arguments")

        rs1 = reg2bin(get_reg(args[0],line_no))
        rs2 = reg2bin(get_reg(args[1],line_no))

        target = args[2].strip()

        if target in labels:
            offset = labels[target] - pc
        else:
            offset = parse_imm(target , line_no)

        if offset % 2 != 0:
            raise AsmParseError(line_no,"offset is incorrectly written")

        offset = offset >> 1
        imm_bin = s2bin(offset , 13 , line_no , "offset")

        funct3 = B_TYPE[op]["funct3"]
        opcode = B_TYPE[op]["opcode"]

        return encode_b(imm_bin,rs2,rs1,funct3,opcode)


    if op in U_TYPE:
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd = reg2bin(get_reg(args[0],line_no))
        imm_val = parse_imm(args[1],line_no)

        imm_bin = u2bin(imm_val,20)
        opcode = U_TYPE[op]["opcode"]

        return encode_u(imm_bin , rd , opcode)

    if op=="jal":
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd = reg2bin(get_reg(args[0],line_no))
        target = args[1]

        if target in labels:
            offset = labels[target] - pc
        else:
            offset = parse_imm(target , line_no)

        imm_bin = s2bin(offset>>1 , 21 , line_no , "offset")
        opcode = J_TYPE["jal"]["opcode"]
        return encode_j(imm_bin , rd , opcode)

    raise AsmParseError(line_no , "operation not supported")


def assemble(lines):
    labels , operations = pass1(lines)
    ensure_virtual_halt(operations)
    output = []
    for inst in operations:
        code = encode_one(inst , labels)
        output.append(code)
    return output

#main

def main():
    if len(sys.argv)!=3:
        print("provide input and output file")
        return

    inp=sys.argv[1]
    out=sys.argv[2]

    try:
        data=parse_file(inp)

        lines=[x["raw"] for x in data]

        # check if file already contains binary
        is_binary = True
        for l in lines:
            s = l.strip()
            if len(s) != 32:
                is_binary = False
                break
            for c in s:
                if c != "0" and c != "1":
                    is_binary = False
                    break

        if is_binary:
            code = [l.strip() for l in lines]
        else:
            code = assemble(lines)

        f=open(out,"w")

        for c in code:
            f.write(c+"\n")

        f.close()

        print("Assembling done")

    except Exception as e:
        print(str(e))



if __name__=="__main__":
    main()
