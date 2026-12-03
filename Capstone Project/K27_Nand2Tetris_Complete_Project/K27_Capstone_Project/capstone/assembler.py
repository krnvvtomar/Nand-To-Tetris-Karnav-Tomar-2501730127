#!/usr/bin/env python3
"""Two-pass Hack assembler for the Nand2Tetris Hack ISA (K=27)."""
from pathlib import Path
import argparse
import re
import sys

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    **{f"R{i}": i for i in range(16)},
    "SCREEN": 16384, "KBD": 24576,
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}
COMP = {
    "0":"0101010", "1":"0111111", "-1":"0111010",
    "D":"0001100", "A":"0110000", "M":"1110000",
    "!D":"0001101", "!A":"0110001", "!M":"1110001",
    "-D":"0001111", "-A":"0110011", "-M":"1110011",
    "D+1":"0011111", "A+1":"0110111", "M+1":"1110111",
    "D-1":"0001110", "A-1":"0110010", "M-1":"1110010",
    "D+A":"0000010", "D+M":"1000010", "D-A":"0010011",
    "D-M":"1010011", "A-D":"0000111", "M-D":"1000111",
    "D&A":"0000000", "D&M":"1000000", "D|A":"0010101",
    "D|M":"1010101",
}

def clean_source(path):
    cleaned = []
    for line_no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("//", 1)[0].strip()
        if line:
            cleaned.append((line_no, re.sub(r"\s+", "", line)))
    return cleaned

def assemble(source_path, output_path=None):
    source_path = Path(source_path)
    lines = clean_source(source_path)
    symbols = dict(PREDEFINED)
    labels = {}
    rom_address = 0

    # Pass 1: labels.
    for line_no, line in lines:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            if not re.fullmatch(r"[A-Za-z_.$:][\w.$:]*", label):
                raise ValueError(f"Line {line_no}: invalid label '{line}'")
            if label in symbols or label in labels:
                raise ValueError(f"Line {line_no}: duplicate or reserved label '{label}'")
            labels[label] = rom_address
        else:
            rom_address += 1

    symbols.update(labels)
    next_variable = 16
    machine = []

    # Pass 2: A- and C-instructions.
    for line_no, line in lines:
        if line.startswith("(") and line.endswith(")"):
            continue
        if line.startswith("@"):
            token = line[1:]
            if token.isdigit():
                value = int(token)
            else:
                if not re.fullmatch(r"[A-Za-z_.$:][\w.$:]*", token):
                    raise ValueError(f"Line {line_no}: invalid A-instruction '{line}'")
                if token not in symbols:
                    symbols[token] = next_variable
                    next_variable += 1
                value = symbols[token]
            if not 0 <= value <= 32767:
                raise ValueError(f"Line {line_no}: address out of range in '{line}'")
            machine.append(f"{value:016b}")
            continue

        # C-instruction: dest=comp;jump (either side may be absent).
        if line.count("=") > 1 or line.count(";") > 1:
            raise ValueError(f"Line {line_no}: invalid C-instruction '{line}'")
        dest_part, rest = (line.split("=", 1) if "=" in line else ("", line))
        comp_part, jump_part = (rest.split(";", 1) if ";" in rest else (rest, ""))
        if comp_part not in COMP or dest_part not in DEST or jump_part not in JUMP:
            raise ValueError(f"Line {line_no}: invalid instruction '{line}'")
        machine.append("111" + COMP[comp_part] + DEST[dest_part] + JUMP[jump_part])

    output_path = Path(output_path) if output_path else source_path.with_suffix(".hack")
    output_path.write_text("\n".join(machine) + "\n", encoding="utf-8")

    # K mod 3 = 0: save every label and variable address.
    symbol_lines = ["// K=27; labels and variables (predefined symbols excluded)"]
    for name, address in sorted({**labels, **{k:v for k,v in symbols.items()
                                               if k not in PREDEFINED and k not in labels}}.items()):
        symbol_lines.append(f"{name}={address}")
    (output_path.parent / "symbols.txt").write_text("\n".join(symbol_lines) + "\n", encoding="utf-8")
    return len(machine), output_path

def main():
    parser = argparse.ArgumentParser(description="Assemble a Hack .asm file into a .hack file.")
    parser.add_argument("source", help="input .asm file")
    parser.add_argument("-o", "--output", help="output .hack file")
    args = parser.parse_args()
    try:
        count, output = assemble(args.source, args.output)
        print(f"Success: wrote {count} instructions to {output}")
        print(f"Symbol table written to {output.parent / 'symbols.txt'}")
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
