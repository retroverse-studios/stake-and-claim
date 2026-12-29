; The title's small letters. The bytes are made by tools/screen.py
; (titletext.inc): 30 for a line, five rows for each of the six bytes the
; players show across it. Called from the title's slice through FARW.

; WordsSlot: write line HT2, 0 to 4, of the small letters. Which words
; depends on the page (Q+3) and the choices.
        SUBROUTINE
WordsSlot
        ldx HT2
        ldy #0                  ; Y = which line of letters. 0: nothing
        lda Q+3
        beq .title
        lsr
        bcs .set
        dex                     ; the menu after a game: its three lines are the middle ones
        cpx #3
        bcs .have
        txa
        adc #TX_OVER            ; (carry clear)
        bne .ay
.title
        cpx #1                  ; the title: START, SETTINGS, and a picture with its word
        bne .t2
        ldy #TX_START
.t2     cpx #2
        bne .t4
        ldy #TX_SETTINGS
.t4     cpx #4
        bne .have
        lda ACT
        clc
        adc #TX_ANIM
        bne .ay
.set    cpx #0                  ; the settings: one person or two,
        bne .s1
        ldy #TX_ONE
        jsr WordsTwo
        bne .have
        iny
        bne .have
.s1     dex
        bne .s2
        lda SET                 ; the rival's level, or nothing with two players,
        clc
        adc #1
        and #$03                ; 0 easy, 1 normal, 2 hard, 3 a person
        cmp #3
        beq .have
        clc
        adc #TX_EASY
        bne .ay
.s2     dex
        bne .s3
        ldy #TX_FOG             ; the fog, on or off,
        bit SET
        bpl .have
        iny
        bne .have
.s3     dex
        bne .s4
        ldy #TX_SOUND           ; the sound,
        bit RIVAL
        bpl .have
        iny
        bne .have
.s4     lda SET                 ; and the land's name
        lsr
        lsr
        and #$1F
        clc
        adc #TX_LAND
.ay     tay
.have   lda TxLo,y
        sta TQ
        lda TxHi,y
        sta TQ+1
        lda HT2                 ; the line's first row in each table: five times its number
        asl
        asl
        adc HT2
        sta HX
        ldy #0
        lda #6
        sta HN
.t      ldx HX
        lda #5
        sta HT3
.r      sty HT
        lda (TQ),y
        jsr HudWr
        inx
        ldy HT
        iny
        dec HT3
        bne .r
        lda HX
        clc
        adc #TXT_STEP
        sta HX
        dec HN
        bne .t
        rts

; WordsTwo: Z set if player 2 is a person. Keeps X and Y.
WordsTwo
        lda SET
        and #$03
        cmp #$02
        rts
