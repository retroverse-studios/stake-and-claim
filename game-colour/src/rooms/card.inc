; The report card: the title room's third page, shown after a game. Called
; from the title's slice through FARW, at the address the title's words are
; at in their slice, so the title calls one or the other by the slice alone.
;
; A realm's card is two halves of five lines. MSEL says which: bit 1 the
; realm (0 red, 1 blue), bit 0 the half.
;
;   RED WON           HOME TAKEN
;   LOOKED 12/31      SQUARES   26
;   IDLE       2      LOST       3
;   RICH    5/8       FOOD 12  +7
;   LOOK AROUND       GOLD 30  +4
;
; LOOKED: turns with a look round, of the turns that had something left to
; find. IDLE: turns ended with nothing done, when the store could pay for a
; claim or a farm. RICH: farms on plain and mines on hill, of all the farms
; and mines built. The last line of the first half is one thing to try next
; time: the first that fits, in the order ../model/game.py's report() has.
; LOST: squares the other realm took by force. FOOD and GOLD: what was left
; in store, and what came in each turn at the end.
;
; The board keeps the counts as the game goes (board.inc, BoardStat), in its
; RAM bank, and leaves the stores and the incomes there when the game ends.
;
; A line is 12 letters, each in a cell of 4 dots: the 48 dots of the two
; players. It is made in six parts, one of the six bytes at a time, a part
; a call, so that a call fits in what is left of a frame. Q+1 is the part.

CB      = pbuf                  ; the line: 12 letters, each its place in CardFont
CXR     = pbuf+12               ; where the line's rows are in each table
CPL     = pbuf+13               ; the card's realm: 0 or 1
CT      = pbuf+14
CT2     = pbuf+15
CN      = pbuf+16               ; the pair of letters being written
CCOL    = pbuf+17               ; where the next word goes

        SUBROUTINE
CardSlot
        lda #0
        ldx #11
.z      sta CB,x
        dex
        bpl .z
        sta CCOL
        lda MSEL
        lsr
        sta CPL                 ; (carry: the second half)
        lda HT2
        bcc .half
        adc #4                  ; (carry set: five more)
.half   tax
        lda CardLo,x
        sta CT
        lda CardHi,x
        sta CT+1
        jsr .make
        ldx Q+1                 ; this part's byte: two letters
        lda HT2
        asl
        asl
        adc HT2
        adc CardStep,x
        sta CXR
        txa
        asl
        sta CN
        lda #0
        sta CT
.row    ldx CN
        lda CB,x
        clc
        adc CT
        tay
        lda CardFont,y
        asl
        asl
        asl
        asl
        sta CT2
        lda CB+1,x
        clc
        adc CT
        tay
        lda CardFont,y
        ora CT2
        pha
        lda CXR
        clc
        adc CT
        tax
        pla
        jsr HudWr
        inc CT
        lda CT
        cmp #5
        bne .row
        inc Q+1                 ; the next part, in another call
        lda Q+1
        cmp #6
        bcs .last
        ldx HT2
        lda CardBit,x
        ora HDIRT
        sta HDIRT
        rts
.last   lda #0
        sta Q+1
        rts
.make   jmp (CT)

CardStep .byte 0, TXT_STEP, 2*TXT_STEP, 3*TXT_STEP, 4*TXT_STEP, 5*TXT_STEP
CardBit .byte $01, $02, $04, $08, $10
CardLo  .byte <CardHead, <CardLooked, <CardIdle, <CardRich, <CardTip
        .byte <CardHow, <CardSquares, <CardLost, <CardFood, <CardGold
CardHi  .byte >CardHead, >CardLooked, >CardIdle, >CardRich, >CardTip
        .byte >CardHow, >CardSquares, >CardLost, >CardFood, >CardGold

; CardPut: the word at X in CardStr, to the line from CCOL on.
        SUBROUTINE
CardPut ldy CCOL
.l      lda CardStr,x
        cmp #$FF
        beq .e
        sta CB,y
        inx
        iny
        bne .l
.e      sty CCOL
        rts

; CardNum: the number A, 0 to 99, with its units in place Y of the line.
; CardNumL: from CCOL on, with no gap before it.
        SUBROUTINE
CardNumL
        ldy CCOL
        cmp #10
        bcc CardNum
        iny
CardNum ldx #0
.t      cmp #10
        bcc .u
        sbc #10
        inx
        bne .t
.u      jsr .five
        sta CB,y
        txa
        beq .o
        jsr .five
        sta CB-1,y
.o      rts
.five   sta CT                  ; a digit's letter: five times it, after the 0's
        asl
        asl
        adc CT
        adc #CH_0
        rts

; CardStat: A = the count A (ST_...) of the card's realm. CardOther: of the
; other realm.
        SUBROUTINE
CardOther
        ldx CPL
        bne .a
        beq .b
CardStat
        ldx CPL
        beq .a
.b      ora #8
.a      clc
        adc #V_ST
        tax
        jmp BoardRd

; CardRam: A = the byte at X in the board's RAM, or the one after it for
; realm 2.
CardRam txa
        clc
        adc CPL
        tax
        jmp BoardRd

; CardWon: Z set if the card's realm won.
CardWon lda WINNER
        and #$03
        sec
        sbc #1
        cmp CPL
        rts

; The lines.
        SUBROUTINE
CardHead
        lda WINNER
        and #$03
        bne .who
        ldx #S_A_DRAW
        jmp CardPut
.who    ldx #S_RED
        lda CPL
        beq .red
        ldx #S_BLUE
.red    jsr CardPut
        inc CCOL
        ldx #S_WON
        jsr CardWon
        beq .won
        ldx #S_LOST
.won    jmp CardPut

CardLooked
        ldx #S_LOOKED
        jsr CardPut
        lda #ST_MISS
        jsr CardStat
        sta CT2
        lda #ST_LOOK
        jsr CardStat
        pha
        clc
        adc CT2
        sta CT2
        pla
CardOf  ldy #8                  ; A of CT2: "nn/nn" at the end of the line
        jsr CardNum
        lda #CH_SLASH
        sta CB+9
        lda #10
        sta CCOL
        lda CT2
        jmp CardNumL

CardIdle
        ldx #S_IDLE
        jsr CardPut
        lda #ST_IDLE
        jsr CardStat
CardEnd ldy #11
        jmp CardNum

CardRich
        ldx #S_RICH
        jsr CardPut
        lda #ST_FARM
        jsr CardStat
        sta CT2
        lda #ST_MINE
        jsr CardStat
        clc
        adc CT2
        sta CT2
        lda #ST_FRICH
        jsr CardStat
        pha
        lda #ST_MRICH
        jsr CardStat
        sta CN
        pla
        clc
        adc CN
        jmp CardOf

        SUBROUTINE
CardHow lda WINNER
        and #$03
        bne .how
        ldx #S_ALL_LEVEL
        jmp CardPut
.how    lda WINNER
        lsr
        lsr
        lsr
        lsr
        tay
        ldx CardHows-1,y
        jmp CardPut
CardHows .byte S_HOME_TAKEN, S_BY_SQUARES, S_BY_STORES

CardSquares
        ldx #S_SQUARES
        jsr CardPut
        ldx #V_CNT1
        jsr CardRam
        jmp CardEnd

CardLost
        ldx #S_LOST
        jsr CardPut
        lda #ST_TOOK
        jsr CardOther
        jmp CardEnd

        SUBROUTINE
CardFood
        ldx #S_FOOD
        jsr CardPut
        ldx #V_INC
        jsr CardRam
        sta CT2
        ldx #V_END
.store  jsr CardRam
        ldy #6
        jsr CardNum
        lda #CH_PLUS
        sta CB+9
        lda #10
        sta CCOL
        lda CT2
        jmp CardNumL
CardGold
        ldx #S_GOLD
        jsr CardPut
        ldx #V_INC+2
        jsr CardRam
        sta CT2
        ldx #V_END+2
        bne .store

; One thing to try next time.
        SUBROUTINE
CardTip lda #ST_IDLE
        jsr CardStat
        ldy #TIP_NEVER
        cmp #T_IDLE
        bcs .tip
        lda #ST_LOOK
        jsr CardStat
        sta CT2
        lda #ST_MISS
        jsr CardStat
        cmp #T_MISS
        bcc .nl
        cmp CT2
        beq .nl
        ldy #TIP_LOOK
        bcs .tip                ; more looks missed than taken
.nl     lda #ST_TOOK
        jsr CardStat
        clc
        adc #T_LOST
        sta CT2
        lda #ST_TOOK
        jsr CardOther
        ldy #TIP_FORTS
        cmp CT2
        bcs .tip
        lda #ST_FRICH
        jsr CardStat
        sta CT2
        lda #ST_FARM
        jsr CardStat
        sec
        sbc CT2
        ldy #TIP_PLAINS
        cmp #T_POOR
        bcs .tip
        lda #ST_MRICH
        jsr CardStat
        sta CT2
        lda #ST_MINE
        jsr CardStat
        sec
        sbc CT2
        ldy #TIP_HILLS
        cmp #T_POOR
        bcs .tip
        ldx #V_END+2
        jsr CardRam
        ldy #TIP_GOLD
        cmp #T_HOARD
        bcs .tip
        ldx #V_END
        jsr CardRam
        ldy #TIP_MINES
        cmp #T_GLUT
        bcs .tip
        ldy #TIP_WELL
        jsr CardWon
        beq .tip
        ldy #TIP_TRY
.tip    ldx CardTips,y
        jmp CardPut
