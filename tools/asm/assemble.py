"""Assemble a .s file of this folder (pip install keystone-engine capstone) and list its calls and literal loads.

    python -X utf8 tools/asm/assemble.py tools/asm/tags.s     prints the hex for tools/engine.py
"""
import re
import sys

import capstone
import keystone


def main():
    src = re.sub(r"@.*", "", open(sys.argv[1], encoding="utf-8").read())
    code = bytes(keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_THUMB).asm(src, 0)[0])
    for i in capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB).disasm(code, 0):
        if i.mnemonic == "bl":
            print(f"{i.address:#x} bl {i.op_str}")
        elif "[pc" in i.op_str:
            print(f"{i.address:#x} literal at {(i.address + 4 & ~3) + int(i.op_str.split('#')[1].rstrip(']'), 0):#x}")
    print(len(code), code.hex())


if __name__ == "__main__":
    main()
