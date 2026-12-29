; TitleChange: the stick was pushed left or right on the settings: change
; line MSEL. TMP = the lines of letters to write again. Called from the
; title's slice through FARW, which has no room for it.
        SUBROUTINE
TitleChange
        ldy #1                  ; Y = 1 for right, $FF for left
        bit joy
        bmi .go
        ldy #$FF
.go     ldx MSEL
        beq TitlePlayers
        dex
        beq TitleRival
        dex
        beq .fog
        dex
        beq .sound
        lda SET                 ; the land: the next or the one before, and round
        lsr
        lsr
        and #$1F
        sta TMP
        tya
        clc
        adc TMP
        bpl .lo
        lda #NLANDS-1
.lo     cmp #NLANDS
        bcc .set
        lda #0
.set    asl
        asl
        sta TMP
        lda SET
        and #$83
        ora TMP
        sta SET
        lda #$10
        bne .done
.fog    lda SET
        eor #$80
        sta SET
        lda #$04
        bne .done
.sound  lda RIVAL
        eor #$80
        sta RIVAL
        lda #$08
.done   sta TMP
        rts


; TitlePlayers: one player, against the rival last chosen, or two.
        SUBROUTINE
TitlePlayers
        lda SET
        and #$03
        cmp #$02
        bne .two
        lda RIVAL
        and #$03
        bpl .who                ; (always)
.two    sta TMP
        lda RIVAL
        and #$80
        ora TMP
        sta RIVAL
        lda #2
.who    sta TMP
        lda SET
        and #$FC
        ora TMP
        sta SET
        lda #$03                ; the people, and the rival's line
        sta TMP
        rts

; TitleRival: the next level or the one before, Y = 1 or $FF: easy, normal,
; hard and round. In SET they are 3, 0 and 1.
        SUBROUTINE
TitleRival
        lda SET
        clc
        adc #1
        and #$03                ; 0 easy, 1 normal, 2 hard
        sta TMP
        tya
        clc
        adc TMP
        bpl .lo
        lda #2
.lo     cmp #3
        bcc .ok
        lda #0
.ok     clc
        adc #3
        and #$03
        sta TMP
        lda RIVAL
        and #$80
        ora TMP
        sta RIVAL
        lda SET
        and #$FC
        ora TMP
        sta SET
        lda #$02
        sta TMP
        rts
