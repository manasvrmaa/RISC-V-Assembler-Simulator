from parser import parse_line
from isa import REG, R_TYPE, I_TYPE, S_TYPE, B_TYPE, U_TYPE, J_TYPE
from encode import reg2bin, s2bin, u2bin, encode_r, encode_i, encode_s, encode_b, encode_u, encode_j

class AsmParseError(Exception):
    def __init__(self,line_no:int,msg:str):
        super().__init__(f"Line {line_no}: {msg}")
        self.line_no=line_no
        self.msg=msg



def parse_imm(token, line_no):

    if token=="":
        raise AsmParseError(line_no,"there is no imm value")
    try:
        if token.startswith("0x"):
            value= int(token,16)
        elif token.startswith("0X"):
            value= int(token,16)  
        else:
            value=int(token)     
        return value
    except:
        raise AsmParseError(line_no,"wrong value of immediate:"+token)


def get_reg(token, line_no):
    if token in REG:
        return REG[token]
    else:
        raise AsmParseError(line_no,"wrong register is written")




def pass1(lines):
    pc = 0
    tag={}
    operation=[]
    line_no= 1

    for i in lines:
        data=parse_line(i,line_no)

        if data is None:
            line_no+=1
            continue


        label = data.label
        if label!= None:
            if  label in tag:
                raise AsmParseError(line_no,"there is already a same label name above")
            tag[label]=pc


        if data.kind == "instruction":
            data["pc"]=pc
            operation.append(data)
            pc+=4

        line_no+=1
    return tag,operation





def ensure_virtual_halt(operations):

    if len(operations)==0:
        raise AsmParseError(1,"there is no virtual halt")

    last=operations[-1]

    if last["op"]!="beq":
        raise AsmParseError(last["line_no"], "ther is no Virtual Halt i.e infinite loop")

    args = last["args"]
    if  args!=["zero","zero","0"] and  args!=["zero","zero","0x00000000"]:
        raise AsmParseError(last["line_no"],"ther is no Virtual Halt i.e infinite loop")

    for instruct in operations:
        if instruct==last:
            continue

        if instruct["op"]=="beq":
            args = instruct["args"]
            if args == ["zero","zero","0"] or args == ["zero","zero","0x00000000"]:
                raise AsmParseError(instruct["line_no"],"there is a virtualhalt in between the code")
            


def encode_one(instruction, labels):

    op=instruction["op"]
    args=instruction["args"]
    line_no=instruction["line_no"]
    pc=instruction["pc"]

    if op in R_TYPE:
        if len(args)!=3:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd=reg2bin(get_reg(args[0],line_no))
        rs1=reg2bin(get_reg(args[1],line_no))
        rs2=reg2bin(get_reg(args[2],line_no))


        funct7=R_TYPE[op]["funct7"]
        funct3=R_TYPE[op]["funct3"]
        opcode=R_TYPE[op]["opcode"]
        return encode_r(funct7,rs2,rs1,funct3  ,rd,opcode)



    if op=="lw":
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd=reg2bin(get_reg(args[0], line_no))
        memo=args[1]

        if "(" not in memo or ")" not in memo:
            raise AsmParseError(line_no,"memory is given wrong")
 
        split_data=memo.split("(")

        if len(split_data)<2:
            raise AsmParseError(line_no,"memory is given wrong")
        offset  =split_data[0].strip()
        base_reg=split_data[1].replace(")","").strip()
        rs1=reg2bin(get_reg(base_reg,line_no))
        imm_num=parse_imm(offset,line_no)
        imm_bin=s2bin(imm_num,12,line_no,"imm")


        funct3=I_TYPE["lw"]["funct3"]
        opcode=I_TYPE["lw"]["opcode"]
        return encode_i(imm_bin,rs1,funct3,rd,opcode)




    if op=="sw":
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rs2=reg2bin(get_reg(args[0], line_no))
        memo=args[1]

        if "(" not in memo or ")" not in memo:
            raise AsmParseError(line_no,"memory is given wrong")
        
        split_data=memo.split("(")

        if len(split_data)<2:
            raise AsmParseError(line_no,"memory is given wrong")
        

        offset  =split_data[0].strip()
        base_reg=split_data[1].replace(")","").strip()
        rs1=reg2bin(get_reg(base_reg,line_no))
        imm_num=parse_imm(offset,line_no)
        imm_bin=s2bin(imm_num,12,line_no,"imm")


        funct3=S_TYPE["sw"]["funct3"]
        opcode=S_TYPE["sw"]["opcode"]
        return encode_s(imm_bin,rs2,rs1,funct3,opcode)




    if op=="addi" or op=="sltiu" or op=="jalr":
        if len(args)!=3:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd=reg2bin(get_reg(args[0],line_no))
        rs1=reg2bin(get_reg(args[1],line_no))
        imm_num=parse_imm(args[2],line_no)
        imm_bin=s2bin(imm_num,12,line_no,"imm")


        func3=I_TYPE[op]["funct3"]
        opcode=I_TYPE[op]["opcode"]
        return encode_i(imm_bin,rs1,func3,rd,opcode)




    if op in B_TYPE:
        if len(args)!=3:
            raise AsmParseError(line_no,"wrong number of arguments")

        rs1=reg2bin(get_reg(args[0],line_no))
        rs2=reg2bin(get_reg(args[1],line_no))
        targ=args[2]


        if targ in labels:
            offset=labels[targ]-pc
        else:
            try:
                offset = parse_imm(targ,line_no)
            except AsmParseError:
                raise AsmParseError(line_no,"label not found")
        
        if offset%2!=0:
            raise AsmParseError(line_no,"offset is incorrectly written")

        offset = offset >> 1

        imm_bin=s2bin(offset,13,line_no,"offset")
        funct3=B_TYPE[op]["funct3"]
        opcode=B_TYPE[op]["opcode"]
        return encode_b(imm_bin,rs2,rs1,funct3,opcode)




    if op in U_TYPE:
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd=reg2bin(get_reg(args[0],line_no))
        imm_num=parse_imm(args[1],line_no)
        imm_bin=u2bin(imm_num,20)


        opcod=U_TYPE[op]["opcode"]
        return encode_u(imm_bin,rd,opcod)



    if op=="jal":
        if len(args)!=2:
            raise AsmParseError(line_no,"wrong number of arguments")

        rd=reg2bin(get_reg(args[0],line_no))
        targ=args[1]

        if targ in labels:
            offset=labels[targ]-pc
        else:
            try:
                offset = parse_imm(targ,line_no)
            except AsmParseError:
                raise AsmParseError(line_no,"label not found")

        if  offset%2!=0:
            raise AsmParseError(line_no,"offset is incorrectly written")

        imm_bin = s2bin(offset,21,line_no,"Jump offset")
        opcode=J_TYPE["jal"]["opcode"]
        return encode_j(imm_bin,rd,opcode)


    else:
        raise AsmParseError(line_no,"operation not supported")



        

def assemble(lines):
    tag,operation=pass1(lines)
    ensure_virtual_halt(operation)

    a=[]
    for instr in operation:
        c=encode_one(instr,tag)
        a.append(c)

    return a




