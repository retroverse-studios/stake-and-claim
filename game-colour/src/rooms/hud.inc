; The bars: who is ahead and the turns left, above the board; food and
; gold, the price of the chosen action, and the menu, below it. They are
; bands of playfield blocks in cartridge RAM (main.asm has the layout), and
; this slice rewrites the bytes that change. Reached from the board's slice
; through FART. tools/screen.py is the model of every byte here.

; HudUnit: draw one of the parts asked for in HDIRT.
        SUBROUTINE
HudUnit lda HDIRT
        bpl .menu
        and #$7F                ; clear the six playfield bytes of every band
        sta HDIRT
        lda #2*HUD_N
        sta pcnt
        ldx #8*HUD_N
        jmp HudClr
.menu   and #$20
        bne .domenu
        jmp .mark
.domenu lda #0                  ; the menu: which pictures show, as bits of its four bytes
        sta MM
        sta MM+1
        sta MM+2
        sta MM+3
        lda MODE
        bne .rows               ; none, unless it is the player's move
        ldx #6
.lg     lda MMASK
        and ActBit,x
        beq .nx
        ldy MarkA,x
        lda MM,y
        ora MarkV,x
        sta MM,y
.nx     dex
        bpl .lg
.rows   lda MPH                 ; and their bytes, ten a unit: first the second half,
        eor #10
        sta MPH
        bne .keep
        lda HDIRT               ; then the first, and that is all
        and #$DF
        sta HDIRT
.keep   ldy MPH                 ; MenuV is in the bars' order: a table's five rows, then the next table's
        ldx #O_B+HB_MENU
        tya
        beq .first
        ldx #O_D+HB_MENU
        lda #2
.first  sta HT2                 ; which of the four tables: its bits of MM
        lda #2
        sta HN
.mo     lda #5
        sta HT3
.ml     sty HT
        ldy HT2
        lda MM,y
        ldy HT
        and MenuV,y
        jsr HudWr               ; a row is two bands: the dark line, and the lit one
        inx
        jsr HudWr
        ldy HT
        inx
        iny
        dec HT3
        bne .ml
        txa
        clc
        adc #HUD_N-10
        tax
        inc HT2
        dec HN
        bne .mo
        rts
.mark   lda HDIRT
        and #$10
        beq .price
        lda HDIRT               ; the bar under the chosen action, if the menu shows it
        and #$EF
        sta HDIRT
        lda #0
        ldx #O_B+HB_MARK
        jsr HudWr
        ldx #O_C+HB_MARK
        jsr HudWr
        ldx #O_D+HB_MARK
        jsr HudWr
        ldx #O_E+HB_MARK
        jsr HudWr
        jsr HudOffered
        beq .nomark
        bit RIVAL               ; the end of the turn, tapped once: the bar blinks
        bvc .lit
        lda BLINK
        and #$08
        bne .nomark
.lit    ldy ACT
        ldx MarkX,y
        lda MarkV,y
        jmp HudWr
.nomark rts
.price  lda HDIRT
        and #$08
        beq .num
        lda HDIRT
        and #$F7
        sta HDIRT
        jmp HudPrice
.num    lda HDIRT
        and #$04
        beq .top
        lda HDIRT               ; food and gold. When the game is over, each player's squares
        and #$FB
        sta HDIRT
        lda MODE
        cmp #3
        bne .store
        lda TAX
        ldy #O_B+HB_DIGIT+9
        jsr HudNum
        lda ATK
        jmp .gold
.store  jsr .viewer
        lda FOOD,x
        ldy #O_B+HB_DIGIT+9
        jsr HudNum
        jsr .viewer
        lda GOLD,x
.gold   ldy #O_E+HB_DIGIT+9
        jmp HudNum
.viewer ldx #0                  ; whose stores: player 1's, or with two people the player's whose turn it is
        lda SET
        and #$03
        cmp #$02
        bne .v1
        ldx PLAYER
        dex
.v1     rts
.top    lda HDIRT
        and #$02
        beq .col
        lda HDIRT               ; the bars above the board. All the colours are set
        and #$FD                ; again after them: whose turn it is may have changed
        ora #$01
        sta HDIRT
        lda #0
        sta CPH
        jmp HudTop
.col    ldx CPH                 ; the colours, 16 bytes a unit, from the end of the two tables
        bne .go
        ldx #2*HUD_N
.go     txa
        sec
        sbc #16
        bcs .more
        lda #0
.more   sta HT                  ; where this unit stops
        sta CPH
        bne .c1
        sta HDIRT               ; the last unit
.c1     dex
        lda HudCL,x
        jsr ColOf
        jsr HudWr
        cpx HT
        bne .c1
        rts

; HudOffered: Z clear if it is the player's move and the menu offers the
; chosen action.
        SUBROUTINE
HudOffered
        lda MODE
        bne .no
        ldx ACT
        lda MMASK
        and ActBit,x
        rts
.no     lda #0
        rts

; ColOf: the colour a band has now, from its code in HudCL or HudCR
; (tools/screen.py, rom_code). Bit 0 marks a band that is dark unless the
; picture is filled. Keeps X.
        SUBROUTINE
ColOf   lsr
        bcc .lit
        tay
        lda SWLAST
        and #$40
        bne .fill
        rts                     ; A is 0
.fill   tya
.lit    asl
        beq .ret                ; dark
        cmp #C_WHITE
        beq .ret
        cmp #C_WHO
        bne .fixed
        ldy MODE                ; whose turn it is. When the game is over, who won,
        cpy #3
        bne .turn
        lda WINNER
        and #$03
        bne .pl
        lda #C_WHITE            ; and white if nobody did
        rts
.turn   lda PLAYER
.pl     sec
        sbc #1
        bpl .idx
.fixed  lsr                     ; 4, 6, 8, 10: player 1, player 2, food, gold
        sec
        sbc #2
        cmp #2
        bcc .idx
        ldy MODE                ; when the game is over the numbers are the players'
        cpy #3
        bne .idx
        sec
        sbc #2
.idx    tay
        lda SWLAST
        and #$08
        bne .c
        iny
        iny
        iny
        iny
.c
        lda BarCols,y
.ret    rts

; HudTop: who is ahead, a block for each square more, from the middle
; leftwards for player 1 and rightwards for player 2; and under it the
; turns left.
        SUBROUTINE
HudTop  ldx #V_CNT1
        jsr BoardRd
        sta HT
        inx
        jsr BoardRd
        sta HT2
        lda HT                  ; player 1's lead, and player 2's: one of them is 0
        sec
        sbc HT2
        bcs .p1
        lda #0
.p1     sta HP1
        lda HT2
        sec
        sbc HT
        bcs .p2
        lda #0
.p2     sta HP2
        lda HP1                 ; leftwards: PF2, whose last block is its bit 7,
        jsr .eight
        lda BarHi,y
        ldx #O_C+HB_TOP
        jsr HudWr
        lda HN                  ; then PF1, whose last is its bit 0,
        jsr .eight
        lda BarLo,y
        ldx #O_B+HB_TOP
        jsr HudWr
        lda HN                  ; then PF0, four blocks
        jsr .four
        lda BarHi,y
        ldx #O_A+HB_TOP
        jsr HudWr
        lda HP2                 ; rightwards: PF0, whose first block is its bit 4,
        jsr .four
        lda BarLo,y
        asl
        asl
        asl
        asl
        ldx #O_D+HB_TOP
        jsr HudWr
        lda HN                  ; then PF1, whose first is its bit 7,
        jsr .eight
        lda BarHi,y
        ldx #O_E+HB_TOP
        jsr HudWr
        lda HN                  ; then PF2
        jsr .eight
        lda BarLo,y
        ldx #O_F+HB_TOP
        jsr HudWr
        lda #40                 ; the turns left: all of them when the game is over
        ldy MODE
        cpy #3
        beq .turns
        lda #TURNS+1
        sec
        sbc TURN
.turns  jsr .four               ; from the left: PF0, PF1, PF2, and again
        lda BarLo,y
        asl
        asl
        asl
        asl
        ldx #O_A+HB_TURN
        jsr HudWr
        lda HN
        jsr .eight
        lda BarHi,y
        ldx #O_B+HB_TURN
        jsr HudWr
        lda HN
        jsr .eight
        lda BarLo,y
        ldx #O_C+HB_TURN
        jsr HudWr
        lda HN
        jsr .four
        lda BarLo,y
        asl
        asl
        asl
        asl
        ldx #O_D+HB_TURN
        jsr HudWr
        lda HN
        jsr .eight
        lda BarHi,y
        ldx #O_E+HB_TURN
        jsr HudWr
        lda HN
        jsr .eight
        lda BarLo,y
        ldx #O_F+HB_TURN
        jmp HudWr
; Of A blocks, Y = how many go in this byte, and HN = how many are left.
.four   ldy #4
        cmp #4
        bcs .take
        bcc .all
.eight  ldy #8
        cmp #8
        bcs .take
.all    tay
        lda #0
        sta HN
        rts
.take   sty HT3
        sec
        sbc HT3
        sta HN
        rts

; HudNum: the number A, two digits, to the bands' byte at Y and the nine
; below it, two a row. No tens digit under 10.
        SUBROUTINE
HudNum  sty HX
        ldx #$FF
        sec
.t      inx
        sbc #10
        bcs .t
        adc #10
        sta HT                  ; the ones, times 5
        asl
        asl
        clc
        adc HT
        sta HT
        stx HT2                 ; the tens, times 5
        txa
        asl
        asl
        clc
        adc HT2
        sta HT3
        lda #5
        sta HN
.r      lda #0
        ldx HT2
        beq .no
        ldx HT3
        lda Digit,x
        asl
        asl
        asl
        asl
.no     ldx HT
        ora Digit,x
        ldx HX
        jsr HudWr
        dex                     ; and the line under it, lit if the picture is filled
        jsr HudWr
        dec HX
        dec HX
        inc HT
        inc HT3
        dec HN
        bne .r
        rts

; HudPrice: what the chosen action costs here, if the menu offers it: a
; dash of three blocks for each 5, and under them a dot for each 1 more.
; Under food if it is paid in food, under gold if in gold.
        SUBROUTINE
HudPrice
        lda #0
        sta HPA
        sta HPC
        jsr HudOffered
        beq .have
        ldx ACT
        beq .have               ; exploring is free,
        cpx #6
        beq .have               ; and so is ending the turn
        cpx #1
        bne .gold
        lda TAX                 ; a claim: food
        clc
        adc #R_CLAIM_BASE
        bne .set
.gold   inc HPC
        lda ATK                 ; taking a square
        cpx #5
        beq .set
        lda TAX                 ; a farm or a mine, and a fort is 1 more
        clc
        adc #R_FARM_COST
        cpx #4
        bne .set
        adc #0                  ; (the compare left carry set)
.set    sta HPA
.have   ldx #$FF                ; fives into X, and what is over into HPA
        lda HPA
        sec
.five   inx
        sbc #5
        bcs .five
        adc #5
        sta HPA
        cpx #5
        bcc .f4
        ldx #4                  ; four dashes are all there is room for
.f4     jsr .clear
        txa
        beq .d0
.dash   ldy #3
.dl     sec
        jsr .emit
        dey
        bne .dl
        clc
        jsr .emit
        dex
        bne .dash
.d0     ldx #O_B+HB_FIVES
        jsr .write
        jsr .clear
        ldx HPA
        beq .w2
.dot    sec
        jsr .emit
        clc
        jsr .emit
        dex
        bne .dot
.w2     ldx #O_B+HB_DOTS
; The 16 blocks in HP1 and HP2 to the band whose PF1 byte is at X: under
; food, or three tables on, under gold. Nothing under the other.
.write  stx HX
.pad    lda HN                  ; dark blocks to make up the 16
        cmp #16
        bcs .padded
        clc
        jsr .emit
        jmp .pad
.padded lda HPC
        beq .food
        lda #0                  ; gold
        jsr .pair
        lda HX
        clc
        adc #3*HUD_N
        tax
        bne .blocks
.food   lda HX
        clc
        adc #3*HUD_N
        tax
        lda #0
        jsr .pair
        ldx HX
.blocks lda HP1
        jsr HudWr
        txa
        clc
        adc #HUD_N
        tax
        lda HP2
        jmp HudWr
.pair   jsr HudWr               ; A to the byte at X and the next table's
        sta HT
        txa
        clc
        adc #HUD_N
        tax
        lda HT
        jmp HudWr
.clear  lda #0
        sta HP1
        sta HP2
        sta HN
        rts
; The next block, lit if carry is set. PF1 shows
; its bit 7 first and PF2 its bit 0, so the first eight roll in from the
; right and the rest from the left. Keeps X and Y.
.emit   lda HN
        and #$F8
        beq .one
        and #$10                ; (and leaves carry alone)
        bne .x
        ror HP2
        inc HN
.x      rts
.one    rol HP1
        inc HN
        rts
