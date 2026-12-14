; This cartridge's routines for the fixed slice: the ones that must run
; while cartridge RAM is in the window, when no room's code is, and the
; call from one slice into another.

; PutSquares: the two squares in pbuf to the picture. X = their first column
; of 8 dots (0, 3, 6 or 9), Y = their top row as the kernel counts, 79 - row.
; pbuf is three columns of ten rows, top row first.
        SUBROUTINE
PutSquares
        stx PCOL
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

; Switches: the console's switches, for the title and the board. TV type: colour is light on black, black and white
; is ink on paper. Left difficulty: B is scanlines, A is flicker.
        SUBROUTINE
Switches
        lda SWCHB
        and #$40
        sta flicker
        lda SWCHB
        and #$08
        beq .bw
        lda #$00
        ldx #LAMP
        bne .set
.bw     lda #PAPER
        ldx #INK
.set    sta COLUBK
        stx COLUP0
        stx COLUP1
        rts

; PutBar: the 12 bytes in pbuf across the picture, on the two rows under the
; board (61 and 62; the kernel counts them 18 and 17).
        SUBROUTINE
PutBar  lda #RAM_PIC
        sta $3E
        ldx #11
.col    lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        ldy #18
        lda pbuf,x
        sta (wp),y
        dey
        sta (wp),y
        dex
        bpl .col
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

; SeeSq: the player has now seen square X (SEEM says which bits). Keeps X.
SeeSq   ldy #RAM_BOARD
        sty $3E
        lda $F000,x
        ora SEEM
        sta $F400,x
        ldy curslice
        sty $3F
        rts

; Nbrs: square X into SQB, and the squares north, east, south and west of
; it into NB0 to NB3, with 0 for one that is off the board. Keeps X.
        SUBROUTINE
Nbrs    ldy #RAM_BOARD
        sty $3E
        lda #0
        sta NB0
        sta NB1
        sta NB2
        sta NB3
        lda $F000,x
        sta SQB
        cpx #8
        bcc .a
        txa
        sec
        sbc #8
        tay
        lda $F000,y
        sta NB0
.a      cpx #40
        bcs .b
        txa
        clc
        adc #8
        tay
        lda $F000,y
        sta NB2
.b      txa
        and #7
        beq .c
        dex
        lda $F000,x
        sta NB3
        inx
.c      txa
        and #7
        cmp #7
        beq .d
        inx
        lda $F000,x
        sta NB1
        dex
.d      ldy curslice
        sty $3F
        rts

; Tally: for the owner whose bits are in A ($10 or $20): TCNT = how many
; squares they hold, TFOOD and TGOLD = what those give a turn, the home's
; share included.
        SUBROUTINE
Tally   sta TOWN
        lda #RAM_BOARD
        sta $3E
        lda #0
        sta TCNT
        lda #R_HOME_FOOD
        sta TFOOD
        lda #R_HOME_GOLD
        sta TGOLD
        ldx #NSQUARES-1
.l      lda $F000,x
        and #$30
        cmp TOWN
        bne .n
        inc TCNT
        lda $F000,x
        and #$0F                ; what is built, times 4, plus the land
        tay
        lda FoodOf,y
        clc
        adc TFOOD
        sta TFOOD
        lda GoldOf,y
        clc
        adc TGOLD
        sta TGOLD
.n      dex
        bpl .l
        lda curslice
        sta $3F
        rts
        YIELDS

; Hidden: A = how many of square RSQ and the eight round it the player has
; not seen.
        MAC HIDDEN1
        lda $F000,x
        and SEEB
        eor SEEB
        cmp #1                  ; the carry is set if it is not seen
        lda R2
        adc #0
        sta R2
        ENDM
        SUBROUTINE
Hidden  ldy #RAM_BOARD
        sty $3E
        lda #0
        sta R2
        lda RSQ
        and #7
        sta R1
        ldx RSQ
        jsr HiddenRow
        lda RSQ
        cmp #8
        bcc .nt
        sbc #8
        tax
        jsr HiddenRow
.nt     lda RSQ
        cmp #40
        bcs .nb
        adc #8
        tax
        jsr HiddenRow
.nb     lda curslice
        sta $3F
        lda R2
        rts

        SUBROUTINE
HiddenRow
        HIDDEN1
        lda R1
        beq .l
        dex
        HIDDEN1
        inx
.l      lda R1
        cmp #7
        beq .r
        inx
        HIDDEN1
.r      rts

; FarCall: call the routine at FJ in slice Y, and come back to the
; board's. While it runs, curslice is that slice, so the routines
; above return to it.
        SUBROUTINE
FarCall sty curslice
        sty $3F
        jsr .go
        lda #SL_MENU
        sta curslice
        sta $3F
        rts
.go     jmp (FJ)
