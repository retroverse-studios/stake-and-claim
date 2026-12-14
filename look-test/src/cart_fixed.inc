; This cartridge's routines for the fixed slice: the ones that must run
; while cartridge RAM is in the window, when no room's code is.

; PutSquares: the two squares in pbuf to the picture. X = their first column
; of 8 dots (0, 3, 6 or 9), Y = their top row as the kernel counts, 79 - row.
; pbuf is three columns of ten rows, top row first.
        SUBROUTINE
PutSquares stx PCOL
        sty PTOP
        lda #RAM_PIC
        sta $3E
        ldx #0
.col    ldy PCOL
        lda ColWLo,y
        sta wp
        lda ColWHi,y
        sta wp+1
        ldy PTOP
        lda #10
        sta PCNT
.row    lda pbuf,x
        sta (wp),y              ; never crosses a page: the kit's columns are laid so
        dey
        inx
        dec PCNT
        bne .row
        inc PCOL
        cpx #30
        bne .col
        lda curslice
        sta $3F
        rts

; BoardRd: A = square X of the board. BoardWr: A to square X. X is under
; 48, so neither index crosses a page. Both keep X.
        SUBROUTINE
BoardRd ldy #RAM_BOARD
        sty $3E
        lda $F000,x
        ldy curslice
        sty $3F
        rts

BoardWr ldy #RAM_BOARD
        sty $3E
        sta $F400,x
        ldy curslice
        sty $3F
        rts
