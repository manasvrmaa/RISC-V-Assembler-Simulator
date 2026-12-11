base_mem=0x00010000

def execute(inst,state):
    t=inst["type"]

    if t=="R":
        rd=inst["rd"]
        rs1=inst["rs1"]
        rs2=inst["rs2"]

    
        if inst["funct3"]=="000":
            if inst["funct7"]=="0000000":
                val=state.reg[rs1]+state.reg[rs2]
                val=val%(2**32)
                state.reg[rd]=val
            elif inst["funct7"]=="0100000":
                val=state.reg[rs1]-state.reg[rs2]
                val=val%(2**32)
                state.reg[rd]=val

    
        elif inst["funct3"]=="010":
            a=state.reg[rs1]
            b=state.reg[rs2]

            
            if a>=2**31:
                a=a-2**32
            if b>=2**31:
                b=b-2**32

            if a<b:
                state.reg[rd]=1
            else:
                state.reg[rd]=0

    
        elif inst["funct3"]=="011":
            a=state.reg[rs1]%(2**32)
            b=state.reg[rs2]%(2**32)

            if a<b:
                state.reg[rd]=1
            else:
                state.reg[rd]=0

    
        elif inst["funct3"]=="100":
            val=state.reg[rs1]^ state.reg[rs2]
            val=val%(2**32)
            state.reg[rd]=val

    
        elif inst["funct3"]=="001":
            shift=state.reg[rs2]%32
            val=state.reg[rs1]<<shift
            val=val%(2**32)
            state.reg[rd]=val

    
        elif inst["funct3"]=="101":
            shift=state.reg[rs2]%32
            val=(state.reg[rs1]%(2**32))>>shift
            state.reg[rd]=val

    
        elif inst["funct3"]=="110":
            val=state.reg[rs1] | state.reg[rs2]
            val=val % (2**32)
            state.reg[rd]=val

    
        elif inst["funct3"]=="111":
            val=state.reg[rs1] & state.reg[rs2]
            val=val%(2**32)
            state.reg[rd]=val
        state.pc+=4



    elif t=="I":
        rd=inst["rd"]
        rs1=inst["rs1"]
        imm=inst["imm"]


        if "jalr" in inst:
            a=state.pc+4
            state.reg[rd]=a%(2**32)
            targ=state.reg[rs1]+imm
            targ=targ-(targ%2)   
            state.pc=targ%(2**32)
            return False

    
        elif inst["funct3"]=="000":
            val=state.reg[rs1]+imm
            val=val%(2**32)
            state.reg[rd]=val

        elif inst["funct3"]=="011":
            a=state.reg[rs1]%(2**32)
            b=imm%(2**32)

            if a<b:
                state.reg[rd]=1
            else:
                state.reg[rd]=0
        state.pc+=4



    elif t=="LW":
        rd=inst["rd"]
        rs1=inst["rs1"]
        imm=inst["imm"]
        pos=state.reg[rs1]+imm
        idx=(pos-base_mem)//4
        val=state.mem[idx]
        val=val%(2**32)
        state.reg[rd]=val
        state.pc+=4


    elif t=="SW":
        rs1=inst["rs1"]
        rs2=inst["rs2"]
        imm=inst["imm"]
        pos=state.reg[rs1]+imm
        idx=(pos-base_mem)//4
        val=state.reg[rs2]%(2**32)
        state.mem[idx]=val
        state.pc+=4



    
    elif t=="B":
        rs1=inst["rs1"]
        rs2=inst["rs2"]
        imm=inst["imm"]

        
        if inst["funct3"]=="000":
            if state.reg[rs1]==state.reg[rs2]:
                if rs1==0 and rs2==0 and imm==0:
                    return True
                state.pc+=imm
            else:
                state.pc+=4

    
        elif inst["funct3"]=="001":
            if state.reg[rs1]!=state.reg[rs2]:
                state.pc+=imm
            else:
                state.pc+=4

    
        elif inst["funct3"]=="100":
            a=state.reg[rs1]
            b=state.reg[rs2]
            if a>=2**31:
                a=a-2**32
            if b>=2**31:
                b=b-2**32
            if a<b:
                state.pc+=imm
            else:
                state.pc+=4

    
        elif inst["funct3"]=="101":
            a=state.reg[rs1]
            b=state.reg[rs2]
            if a>=2**31:
                a=a-2**32
            if b>=2**31:
                b=b-2**32
            if a>=b:
                state.pc+=imm
            else:
                state.pc+=4



        elif inst["funct3"]=="110":
            a=state.reg[rs1]%(2**32)
            b=state.reg[rs2]%(2**32)
            if a<b:
                state.pc+=imm
            else:
                state.pc+=4

        

        elif inst["funct3"]=="111":
            a=state.reg[rs1]%(2**32)
            b=state.reg[rs2]%(2**32)
            if a>=b:
                state.pc+=imm
            else:
                state.pc+=4



    elif t=="U":
        rd=inst["rd"]
        imm=inst["imm"]  
        val=imm*(2**12)

        if inst["opcode"]=="LUI":
            state.reg[rd]=val%(2**32)
        elif inst["opcode"]=="AUIPC":
            temp=state.pc+val
            state.reg[rd]=temp%(2**32)

        state.pc+=4




    elif t=="J":
        rd=inst["rd"]
        imm=inst["imm"]
        a=state.pc+4
        state.reg[rd]=a%(2**32)
        state.pc=(state.pc+imm)%(2**32)


    state.reg[0]=0
    return False