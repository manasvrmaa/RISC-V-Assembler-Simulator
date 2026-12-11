import sys
from parser import parse_file, AsmParseError
from errors import AssemblerError
from assembler_core import assemble

def main():

    if len(sys.argv)!=3:
        print("please provide input and output file.")
        sys.exit(1)

    inp=sys.argv[1]
    out=sys.argv[2]

    try:

        data = parse_file(inp)
        lines = [x.raw for x in data]
        code = assemble(lines)

        with open(out,"w") as f:
            for i in code:
                f.write(i+"\n")


        print("Assembling is done,output is saved")

    except AsmParseError as e:
        print(str(e))
        sys.exit(1)

    except AssemblerError as e:
        print(str(e))
        sys.exit(1)

    except FileNotFoundError:
        print("there is no input file")
        sys.exit(1)


if __name__=="__main__":
    main()