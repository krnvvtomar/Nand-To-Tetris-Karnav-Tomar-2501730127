# Nand to Tetris Capstone — K = 27

## Personal calculations
- `K = 27`
- `K mod 3 = 0`: the assembler exports labels and variables to `symbols.txt`.
- `K mod 4 = 3`: box width = `16 × (3 + 1) = 64 pixels` (4 Hack words).
- Top row = 27; height = 20 rows.
- First screen word = `SCREEN + 32 × 27 = 16384 + 864 = 17248`.
- The rectangle occupies 4 words × 20 rows = 80 screen words. The code skips 28 words after each row.

## Folder contents
- `CPU.hdl`, `Memory.hdl`, `Computer.hdl`: computer HDL.
- `assembler.py`: two-pass Hack assembler; new variables start at RAM address 16.
- `Box.asm`: key-controlled 64 × 20 pixel rectangle.
- `Box.hack`: assembled machine code.
- `symbols.txt`: labels and variables exported by the K=27 feature.
- `report/`: editable report and PDF report.

## Assemble and run
Python 3 is required.

```bash
cd capstone
python assembler.py Box.asm
```

Open the project in the Nand2Tetris tools:
1. Open the HDL files in the Hardware Simulator. Test CPU, Memory, and Computer using the official `.tst` files supplied with your course/lab.
2. Open `Box.hack` in the CPU Emulator (load `Box.asm` only if you are checking the source; run the `.hack` output).
3. Set the keyboard input to any key. A black rectangle should appear at row 27, 64 pixels wide and 20 pixels tall. Release the key and it should clear.
4. Capture your own screenshots of the official test results and the running box, then insert them into the report.

## Important submission note
The assignment sheet says to include HDL files, assembler, `Box.asm`, and `Box.hack` in a `capstone/` folder in your existing lab repository. The official test scripts and screenshots are course/lab materials; they are not fabricated or included here. The HDL uses the standard built-in Nand2Tetris primitive chips (including ALU, registers, RAM16K, Screen, Keyboard, and ROM32K). State this in your report if you use these files as-is.
