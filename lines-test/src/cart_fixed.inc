; This cartridge's routines for the fixed slice: the board's display
; routine, and the ones that must run while cartridge RAM is in the window.

; DLINE player, row, colour: one TV line of playfield, read from cartridge
; RAM. player is 0 for player 1's lines and 256 for player 2's. Y is the
; row of squares times 8; row is added to it.
; The playfield is mirrored and PF0 is empty, so a line is PF1, PF2, PF2,
; PF1: 32 blocks in the middle of the screen. The left pair is stored
; before the beam reaches it. The right PF2 must change just as the left
; PF2 ends, so its store is timed to the cycle (DL_WAIT), and none of these
; reads crosses a page: every table starts at a multiple of 64 and Y plus
; the row is under 48.
        MAC DLINE
        sta WSYNC
        lda {3}
        sta COLUPF
        lda DL+{1}+{2},y
        sta PF1
        lda DL+{1}+64+{2},y
        sta PF2
        ldx DL+{1}+192+{2},y
        lda DL+{1}+128+{2},y
        REPEAT DL_WAIT
        nop
        REPEND
        bit colN                ; three cycles: the wait is an odd number
        sta PF2
        stx PF1
        ENDM

; ColKernel: the board's 128 lines, 21 a row of squares and 2 left over.
; tools/lines.py, LINES, is the same list. Entered in the blank line before
; the picture.
        SUBROUTINE
ColKernel
        lda #RAM_DL
        sta $3E
        lda #$11                ; the playfield mirrored. The ball stays 2 wide
        sta CTRLPF
        lda #0
        sta PF0
        ldy #0
.row    DLINE 0, 7, colN        ; the cursor's bar
        DLINE 0, 0, colW        ; the letter: five rows of blocks
        DLINE 256, 0, colE
        DLINE 0, 1, colW
        DLINE 256, 1, colE
        DLINE 0, 2, colW
        DLINE 256, 2, colE
        DLINE 0, 3, colW
        DLINE 256, 3, colE
        DLINE 0, 4, colW
        DLINE 256, 4, colE
        DLINE 0, 5, colT0       ; the land: plain,
        DLINE 0, 5, colT0
        DLINE 0, 6, colT1       ; hill,
        DLINE 0, 6, colT1
        DLINE 256, 5, colT2     ; wood,
        DLINE 256, 5, colT2
        DLINE 256, 6, colT3     ; water
        DLINE 256, 6, colT3
        DLINE 0, 7, colN        ; the cursor's bar again
        sta WSYNC               ; and a dark line
        lda #0
        sta PF1
        sta PF2
        tya
        clc
        adc #8
        tay
        cpy #48
        beq .end
        jmp .row
.end    sta WSYNC               ; 126 lines are drawn: two more, dark
        sta WSYNC
        lda #$10                ; as the kit left them
        sta CTRLPF
        lda #CURSOR_COL
        sta COLUPF
        jmp HiTail

; PutSq: the square in pbuf to the lines. preg, prow and pkeep say where.
        SUBROUTINE
PutSq   lda #RAM_DL
        sta $3E
        ldx preg
        lda #0
        jsr .set
        lda preg
        clc
        adc #4
        tax
        lda #8
        jsr .set
        lda curslice
        sta $3F
        rts
.set    sta pcnt                ; where in pbuf
        lda RegLo,x
        sta rp
        sta wp
        lda RegHi,x
        ora #>DL
        sta rp+1
        ora #>(DLW-DL)
        sta wp+1
        lda prow
        clc
        adc #7
        tay
        lda pcnt
        adc #7
        tax
        lda #8
        sta pcnt
.k      lda (rp),y              ; never crosses a page: each byte's 64 rows start at a multiple of 64
        and pkeep
        ora pbuf,x
        sta (wp),y
        dey
        dex
        dec pcnt
        bne .k
        rts

; Where each player's four playfield bytes start in the bank: 64 apart.
RegLo   .byte $00,$40,$80,$C0,$00,$40,$80,$C0
RegHi   .byte 0,0,0,0,1,1,1,1

; BoardRd: A = square X of the board. BoardWr: A to square X. Both keep X.
        SUBROUTINE
BoardRd ldy #RAM_DL
        sty $3E
        lda BRD,x
        ldy curslice
        sty $3F
        rts

BoardWr ldy #RAM_DL
        sty $3E
        sta BRDW,x
        ldy curslice
        sty $3F
        rts
