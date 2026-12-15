; The title's small letters: one line of them for a row of the board's
; lines or for a line of the bars. The bytes are made by tools/screen.py
; (titletext.inc). Called from the title's slice through FARW.

; WordsRow: draw line HT2. 0 to 5: a row of the board's lines, one playfield
; byte of it, Q+1. 6: the bars' line where food is. 7: where the menu is.
; Which words depends on the page (Q+3) and the choices.
        SUBROUTINE
WordsRow
        ldx HT2
        cpx #6
        bcs .bar
        ldy #0                  ; Y = which of BoardPic. 0: nothing
        lda Q+3
        bne .set
        cpx #4                  ; the title: START and SETTINGS in the last two rows
        bcc .have
        iny
        cpx #4
        beq .have
        iny
        bne .have
.set    cpx #0                  ; the settings: the heading,
        bne .s1
        ldy #BP_SETTINGS
        bne .have
.s1     cpx #3
        bcc .have
        bne .s4
        ldy #BP_ONE             ; one person or two,
        jsr WordsTwo
        bne .have
        iny
        bne .have
.s4     cpx #4
        bne .s5
        lda SET                 ; the rival's level, or nothing with two players,
        clc
        adc #1
        and #$03                ; 0 easy, 1 normal, 2 hard, 3 a person
        cmp #3
        beq .have
        clc
        adc #BP_EASY
        tay
        bne .have
.s5     ldy #BP_FOG             ; and the fog, on or off
        bit SET
        bpl .have
        iny
.have   lda Mul20,y
        sta TMP
        lda Q+1
        sta preg
        asl
        asl
        adc Q+1                 ; five bytes a playfield byte
        adc TMP
        adc #<BoardPic
        sta TQ
        lda #>BoardPic
        adc #0
        sta TQ+1
        ldy HT2
        ldx RowLast,y
        jmp WordsBoard
.bar    ldy #0                  ; Y = which of the bars' lines. 0: nothing
        cpx #7
        beq .b7
        lda Q+3                 ; where food is: nothing on the title, the sound on the settings
        beq .bhave
        ldy #BAR_SOUND
        bit RIVAL
        bpl .bhave
        iny
        bne .bhave
.b7     lda Q+3                 ; where the menu is: a picture and its word, or the land
        bne .land
        lda ACT
        clc
        adc #BAR_ANIM
        bne .by
.land   lda SET
        lsr
        lsr
        and #$1F
        clc
        adc #BAR_LAND
.by     tay
.bhave  lda WBarLo,y
        sta TQ
        lda WBarHi,y
        sta TQ+1
        lda #O_B+HB_DIGIT+9
        cpx #6
        beq WordsBar
        lda #O_B+HB_MENU+9
        bne WordsBar

; WordsTwo: Z set if player 2 is a person. Keeps X and Y.
WordsTwo
        lda SET
        and #$03
        cmp #$02
        rts

; WordsBar: the 25 bytes at TQ to the bars: five playfield bytes, five rows
; each, a row two bands. A = where the first byte's top row is.
        SUBROUTINE
WordsBar
        sta HX
        ldy #0
        lda #5
        sta HN
.t      ldx HX
        lda #5
        sta HT3
.r      sty HT
        lda (TQ),y
        jsr HudWr               ; the lit line, and the one under it, lit if the picture is filled
        dex
        jsr HudWr
        dex
        ldy HT
        iny
        dec HT3
        bne .r
        lda HX
        clc
        adc #HUD_N
        sta HX
        dec HN
        bne .t
        rts

; WordsBoard: the five bytes at TQ to one playfield byte (preg) of row Y of
; the board's lines, a byte every other line, the last at line X of the row.
; The rest of the row's 21 lines are cleared.
        SUBROUTINE
WordsBoard
        lda TRowTop2,y
        sta prow
        lda #0
        sta pkeep
        ldy #20
.z      sta pbuf,y
        dey
        bpl .z
        ldy #4
.c      lda (TQ),y
        sta pbuf,x
        dex
        dex
        dey
        bpl .c
        jmp PutSq
TRowTop2 .byte 0, 21, 42, 63, 84, 105
