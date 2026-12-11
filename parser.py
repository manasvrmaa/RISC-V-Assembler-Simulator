class AsmParseError(Exception):
    def __init__(self,line_no,msg):
        self.line_no=line_no
        self.msg=msg
        Exception.__init__(self,"Line "+str(line_no)+": "+msg)


def strip_comment(line):
    if "//" in line:
        line=line.split("//")[0]
    if "#" in line:
        line=line.split("#")[0]
    return line


def split_label(line,line_no):

    label=None

    if ":" in line:
        parts=line.split(":",1)

        label=parts[0].strip()

        if label=="":
            raise AsmParseError(line_no,"Invalid label")

        rest=parts[1].strip()
        return label,rest

    return None,line


def parse_instruction(text,line_no):

    text=text.strip()

    if text=="":
        raise AsmParseError(line_no,"Missing instruction")

    parts=text.split()

    op=parts[0]

    args=[]

    if len(parts)>1:
        rest=" ".join(parts[1:])
        rest=rest.replace(" ","")

        args=rest.split(",")

        for a in args:
            if a=="":
                raise AsmParseError(line_no,"Empty operand")

    return op,args


def parse_line(line,line_no):

    raw=line.rstrip("\n")

    cleaned=strip_comment(raw).strip()

    if cleaned=="":
        return None


    label,rest=split_label(cleaned,line_no)

    if label!=None and rest=="":
        return {
            "type":"label_only",
            "label":label,
            "line_no":line_no,
            "raw":raw
        }


    if label!=None:
        instr=rest
    else:
        instr=cleaned

    op,args=parse_instruction(instr,line_no)

    return {
        "type":"instruction",
        "label":label,
        "op":op,
        "args":args,
        "line_no":line_no,
        "raw":raw
    }


def parse_file(path):

    out=[]

    f=open(path,"r")

    line_no=1

    for line in f:

        parsed=parse_line(line,line_no)

        if parsed!=None:
            out.append(parsed)

        line_no=line_no+1

    f.close()

    return out


if __name__=="__main__":

    import sys

    if len(sys.argv)!=2:
        print("Usage: python parser.py input.s")
        sys.exit(1)

    try:

        parsed_lines=parse_file(sys.argv[1])

        for item in parsed_lines:

            if item["type"]=="label_only":
                print({"type":"label_only","label":item["label"],"line_no":item["line_no"]})

            else:
                print({
                    "type":"instruction",
                    "label":item["label"],
                    "op":item["op"],
                    "args":item["args"],
                    "line_no":item["line_no"]
                })

    except AsmParseError as e:

        print("Line",e.line_no,":",e.msg)
        sys.exit(1)
