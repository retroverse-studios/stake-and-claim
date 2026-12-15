; This cartridge's routines for the fixed slice: the board's display
; routine, the ones that must run while cartridge RAM is in the window,
; and the call from one slice into another.

; ColKernel: all 160 lines of the board's room. Two lines of who is ahead,
; one of the turns left and a dark one; the board's 126; 29 of bars; and the
; dark line the kit is handed. tools/screen.py, full_screen(), is the same
; list. Entered in the blank line before the picture.
;
; The board. The playfield is mirrored and PF0 is empty, so a line is PF1,
; PF2, PF2, PF1: 32 blocks in the middle of the screen, 4 a square. Every
; line reads its colour and its four bytes from cartridge RAM. The left
; pair is stored before the beam reaches it. The right PF2 must change just
; as the left PF2 ends, so its store is timed to the cycle (DL_WAIT), and no
; read crosses a page.
;
; The bars are bands: six playfield bytes shown for BandLines lines, read
; from cartridge RAM. The playfield is in score mode there, so its left
; half takes COLUP0 and its right half COLUP1, and a band has a colour for
; each. The stores end at cycles 14, 21 and 28, then 42, 49 and 56.
        SUBROUTINE
ColKernel
        lda #RAM_DL
        sta $3E
        ldy #HB_TOP
        lda #$12
        sta CTRLPF
        ldx BandLines,y
.line   sta WSYNC
        lda HColL,y
        sta COLUP0
        lda HA,y
        sta PF0
        lda HB,y
        sta PF1
        lda HC,y
        sta PF2
        lda HColR,y             ; the right half's colour, before the beam is there
        sta COLUP1
        lda HD,y
        sta PF0
        lda HE,y
        sta PF1
        lda HF,y
        sta PF2
        dex
        bne .line
        dey
        ldx BandLines,y
        bne .line
        sta WSYNC               ; a band of no lines: a dark line
        stx PF0
        stx PF1
        stx PF2
        tya
        bne .board
        lda #$10                ; the last band: as the kit left them
        sta CTRLPF
        lda #CURSOR_COL
        sta COLUPF
        lda #CELL_COL
        sta COLUP0
        sta COLUP1
        jmp HiEnd               ; in the 160th line: the kit ends it
.board  lda #$11                ; the board: the playfield mirrored
        sta CTRLPF
        ldy #0
        lda hudlow              ; the filled picture: every other frame a line lower,
        lsr                     ; and a dark line fewer under the board
        bcs .row
        sta WSYNC
.row    sta WSYNC
        lda DLCOL,y
        sta COLUPF
        lda DL,y
        sta PF1
        lda DL+128,y
        sta PF2
        ldx DL+384,y
        lda DL+256,y
        REPEAT DL_WAIT
        nop
        REPEND
        sta PF2                 ; ends at cycle 48
        stx PF1
        iny
        cpy #BLINES
        bne .row
      IF >.row != >*
        ECHO "the board's loop crosses a page"
        ERR
      ENDIF
        lda #$12                ; the last line of a row of squares is dark, and its
        sta CTRLPF              ; bytes are 0: the bars can start from here. Their
        ldx #1                  ; first two bands are a line each
        ldy hudlow
        jmp .line

; How many TV lines each band is shown for. 0 ends a run.
BandLines
        BANDLINES

; PutSq: the square in pbuf, 21 lines, to the display routine's RAM. preg,
; prow and pkeep say where.
        SUBROUTINE
PutSq   lda #RAM_DL
        sta $3E
        ldx preg
        lda RegLo,x
        sta rp
        sta wp
        lda RegHi,x
        sta rp+1
        ora #>(DLW-DL)
        sta wp+1
        lda prow
        clc
        adc #20
        tay
        ldx #20
.k      lda (rp),y              ; never crosses a page: each table starts at a multiple of 128
        and pkeep
        ora pbuf,x
        sta (wp),y
        dey
        dex
        bpl .k
        lda curslice
        sta $3F
        rts
RegLo   .byte <DL, <(DL+128), <(DL+256), <(DL+384)
RegHi   .byte >DL, >(DL+128), >(DL+256), >(DL+384)

; ColRow: the colours of one row of squares' 21 lines. Y = the row's last
; line. TMP = 8 for colour, 0 for black and white.
        SUBROUTINE
ColRow  lda #RAM_DL
        sta $3E
        ldx #20
.l      stx pcnt
        lda LinePat,x
        ora TMP
        tax
        lda Cols,x
        sta DLCOLW,y
        ldx pcnt
        dey
        dex
        bpl .l
        lda curslice
        sta $3F
        rts
; Which colour each line of a row of squares has: the cursor's bar, five
; rows of a picture (a line player 1's, a line player 2's), two lines for
; each kind of land, the cursor's bar again, and a dark line.
LinePat .byte 2, 0,1,0,1,0,1,0,1,0,1, 3,3,4,4,5,5,6,6, 2, 7
; The board's colours: player 1, player 2, the cursor, plain, hill, wood,
; water and dark. Black and white's, then colour's.
Cols    COLS

; HudClr: 0 to the bars' bytes from X-1 down to pcnt.
        SUBROUTINE
HudClr  ldy #RAM_DL
        sty $3E
        lda #0
.l      dex
        sta HUDW,x
        cpx pcnt
        bne .l
        ldy curslice
        sty $3F
        rts

; HudWr: A to byte X of the bars. Keeps X and A.
HudWr   ldy #RAM_DL
        sty $3E
        sta HUDW,x
        ldy curslice
        sty $3F
        rts

; DlColClr: the board's lines' colours to 0, so nothing shows until it is drawn.
        SUBROUTINE
DlColClr
        ldy #RAM_DL
        sty $3E
        lda #0
        ldx #BLINES-1
.l      sta DLCOLW,x
        dex
        bpl .l
        ldy curslice
        sty $3F
        rts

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

; Switches: the console's switches, for the title. TV type: colour is light on black, black and white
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
