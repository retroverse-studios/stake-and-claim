; The title's words: the picture and its word that change every two
; seconds, and the three choices. The bytes are made by tools/screen.py
; (titletext.inc). Called from the title's slice through FARW.

; WordsUnit: draw one of the parts asked for in HDIRT.
;   $40 the picture and its word      $20 the land's name
;   $10 the rival                     $08 the players
; The two that are where the board is take four units each, a playfield
; byte a unit; Q+1 and Q+2 count them.
        SUBROUTINE
WordsUnit
        lda HDIRT
        and #$08
        beq .anim
        ldx #0                  ; 1 PLAYER, or 2 PLAYERS when player 2 is a person
        lda SET
        and #$03
        cmp #$02
        bne .one
        ldx #20
.one    stx TMP
        lda Q+1
        sta preg
        asl
        asl
        adc Q+1                 ; five bytes a playfield byte
        adc TMP
        adc #<PlayersPic
        sta TQ
        lda #>PlayersPic
        adc #0
        sta TQ+1
        ldx #13                 ; the word's rows are lines 5, 7, 9, 11 and 13 of the sixth row
        ldy #5
        jsr WordsBoard
        inc Q+1
        lda Q+1
        cmp #4
        bcc .out
        lda #0
        sta Q+1
        lda #$F7
        bne .done
.anim   lda HDIRT
        and #$40
        beq .rival
        ldx ACT
        lda Q+2
        sta preg
        asl
        asl
        adc Q+2
        adc Mul20,x
        adc #<AnimPic
        sta TQ
        lda #>AnimPic
        adc #0
        sta TQ+1
        ldx #14                 ; lines 6 to 14 of the fifth row
        ldy #4
        jsr WordsBoard
        inc Q+2
        lda Q+2
        cmp #4
        bcc .out
        lda #0
        sta Q+2
        lda #$BF
.done   and HDIRT
        sta HDIRT
.out    rts
.rival  lda HDIRT
        and #$10
        beq .land
        lda SET                 ; plain, shrewd, sharp, or nothing for a person
        clc
        adc #1
        and #$03
        tax
        lda Mul25,x
        clc
        adc #<RivalPic
        sta TQ
        lda #>RivalPic
        adc #0
        sta TQ+1
        lda #O_B+HB_DIGIT+9
        jsr WordsBar
        lda #$EF
        bne .done
.land   lda SET
        lsr
        lsr
        tax
        lda LandLo,x
        sta TQ
        lda LandHi,x
        sta TQ+1
        lda #O_B+HB_MENU+9
        jsr WordsBar
        lda #$DF
        bne .done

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
