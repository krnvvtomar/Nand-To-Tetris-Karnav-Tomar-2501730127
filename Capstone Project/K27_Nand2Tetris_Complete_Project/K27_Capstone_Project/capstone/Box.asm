// K = 27
// Box: top row 27, height 20 rows, width 64 pixels (4 words).
// While a key is pressed, draw black; otherwise clear the same rectangle.

(START)
    @KBD
    D=M
    @DRAW
    D;JNE

// No key: clear the rectangle.
    @0
    D=A
    @COLOR
    M=D
    @PAINT
    0;JMP

(DRAW)
    @0
    D=A
    D=!D
    @COLOR
    M=D

(PAINT)
    // First screen word = SCREEN + 32*27 = 17248.
    @17248
    D=A
    @ADDR
    M=D
    @20
    D=A
    @ROWS
    M=D

(ROWLOOP)
    @4
    D=A
    @WORDS
    M=D

(WORDLOOP)
    @COLOR
    D=M
    @ADDR
    A=M
    M=D

    @ADDR
    M=M+1
    @WORDS
    MD=M-1
    @WORDLOOP
    D;JGT

    // Skip the remaining 28 words to the next screen row.
    @28
    D=A
    @ADDR
    M=D+M

    @ROWS
    MD=M-1
    @ROWLOOP
    D;JGT

    @START
    0;JMP
