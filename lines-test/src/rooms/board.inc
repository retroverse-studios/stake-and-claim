; Board: the land, 8 squares by 6, each a letter of playfield blocks. The
; stick moves a cursor from square to square. Fire gives the square to the
; next owner. SELECT puts the next thing on it. RESET lays the sample
; position out again.
; The picture is made of 512 bytes in cartridge RAM that ColKernel, in the
; fixed slice, reads line by line. BoardDraw writes one square's share.

B_SEED_TICKS    = 12            ; laying out 8 squares
B_DRAW_TICKS    = 28            ; drawing one square

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
BoardInit
        lda #0
        sta SEEDN
        sta QN
        sta SND
        sta CX                  ; the cursor starts on player 1's home, A6
        sta DP
        lda #5
        sta CY
        lda #$0F
        sta TD
        lda #1
        sta RPT
        sta BLINK
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
BoardWork
        cmp #0
        bne .units
        jsr BoardSwitches
        jsr BoardInput
        jsr BoardTick
.units  lda SEEDN               ; first the sample position, 8 squares a unit
        cmp #NSQ
        bcs .draw
        TIME_LEFT B_SEED_TICKS
        bcc .out
        jsr BoardSeed
        jmp .units
.draw   lda QN                  ; squares that changed come first
        beq .full
        TIME_LEFT B_DRAW_TICKS
        bcc .out
        dec QN
        ldx QN
        lda Q,x
        jsr BoardDraw
        jmp .draw
.full   lda DP                  ; then the whole board, if it is being drawn
        cmp #NSQ
        bcs .text
        TIME_LEFT B_DRAW_TICKS
        bcc .out
        lda DP
        jsr BoardDraw
        inc DP
        jmp .draw
.text   lda TD                  ; then the text, half a line a unit
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        jsr BoardText
        jmp .text
.out    rts

        SUBROUTINE
BoardSeed
        lda #8
        sta TMP
.l      ldx SEEDN
        lda Sample,x
        jsr BoardWr
        inc SEEDN
        dec TMP
        bne .l
        rts

; The colours. Dark until the whole board has been drawn once.
        SUBROUTINE
BoardSwitches
        lda #0
        sta COLUBK
        ldx #6
.l      lda #0
        ldy DP
        cpy #NSQ
        bcc .set
        lda Cols,x
.set    sta colW,x
        dex
        bpl .l
        rts

; The cursor blinks, and a sound ends.
        SUBROUTINE
BoardTick
        inc BLINK
        lda BLINK
        and #$0F
        bne .snd
        jsr BoardQueueCur
.snd    lda SND
        beq .out
        dec SND
        bne .out
        lda #0
        sta AUDV0
.out    rts

; BoardCur: X and A = the cursor's square, CY times 8 and CX.
        SUBROUTINE
BoardCur
        lda CY
        asl
        asl
        asl
        ora CX
        tax
        rts

; BoardQueueCur: draw the cursor's square again soon. More than the queue
; holds are let go.
        SUBROUTINE
BoardQueueCur
        jsr BoardCur
        ldx QN
        cpx #Q_SIZE
        bcs .no
        sta Q,x
        inc QN
.no     rts

; The controls.
        SUBROUTINE
BoardInput
        lda SEEDN
        cmp #NSQ
        bcs .go
.done   rts
.go     lda btnNew
        and #$01                ; RESET: the sample position again
        beq .noreset
        lda #ROOM_BOARD
        sta nextroom
        rts
.noreset
        lda btnNew
        and #$02                ; SELECT: the next thing
        beq .nosel
        jmp BoardNextThing
.nosel  lda btnNew
        bpl .stick
        jmp BoardNextOwner      ; fire: the next owner
.stick  lda joy
        bne .push
        lda #1                  ; nothing pushed
        sta RPT
        rts
.push   lda joyNew
        bne .first
        dec RPT                 ; held: move again after a wait
        bne .done
        lda #6
        bne .move
.first  lda #16
.move   sta RPT
        jsr BoardQueueCur       ; where the cursor was
        lda joy
        bpl .nr                 ; bit 7: right
        lda CX
        cmp #7
        bcs .nr
        inc CX
.nr     bit joy
        bvc .nl                 ; bit 6: left
        lda CX
        beq .nl
        dec CX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda CY
        cmp #5
        bcs .nd
        inc CY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda CY
        beq .nu
        dec CY
.nu     lda #1                  ; show the cursor at once where it lands
        sta BLINK
        jsr BoardQueueCur
BoardNamed
        lda TD
        ora #$0C                ; the line about the square under the cursor
        sta TD
        rts

; BoardNextOwner: nobody, player 1, player 2. Given back to nobody, what
; stood there goes. Not a home, and not land not yet seen.
        SUBROUTINE
BoardNextOwner
        jsr BoardCur
        cpx #HOME1
        beq BoardNo
        cpx #HOME2
        beq BoardNo
        jsr BoardRd
        sta SV
        bit SV
        bvc BoardNo
        and #$30
        clc
        adc #$10
        cmp #$30
        bcc .keep
        lda SV
        and #$C3
        jmp BoardChanged
.keep   sta TMP
        lda SV
        and #$CF
        ora TMP
; BoardChanged: A to the cursor's square, X. Draw it, name it, tap.
BoardChanged
        jsr BoardWr
        jsr BoardQueueCur
        jsr BoardNamed
        lda #8
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        bne BoardSound
BoardNo lda #6                  ; a low note: not here
        sta AUDC0
        lda #24
        sta AUDF0
        lda #10
BoardSound
        sta SND
        lda #6
        sta AUDV0
        rts

; BoardNextThing: on a square somebody owns: bare, farm, mine, fort, and
; round. On nobody's: the next land, then not yet seen, and round.
        SUBROUTINE
BoardNextThing
        jsr BoardCur
        cpx #HOME1
        beq BoardNo
        cpx #HOME2
        beq BoardNo
        jsr BoardRd
        sta SV
        bit SV
        bvs .seen
        and #$80                ; not yet seen: seen, and plain
        ora #$40
        bne BoardChanged
.seen   and #$30
        beq .land
        lda SV
        clc
        adc #$04
        and #$0C
        sta TMP
        lda SV
        and #$F3
        ora TMP
        jmp BoardChanged
.land   lda SV
        and #$03
        cmp #$03
        beq .hide
        inc SV
        lda SV
        jmp BoardChanged
.hide   lda SV
        and #$80
        jmp BoardChanged

; BoardDraw: write square A's share of the lines, with the cursor's bars
; if it is there and showing.
        SUBROUTINE
BoardDraw
        sta PP
        tax
        jsr BoardRd
        sta SV
        lda PP
        and #$07
        sta PC
        lda PP
        and #$38
        sta prow
        ldx PC
        lda ColReg,x
        sta preg
        lda ColRev,x
        sta FREV
        lda ColHigh,x
        sta FHIGH
        lda ColKeep,x
        sta pkeep
        ldx #15
        lda #0
.z      sta pbuf,x
        dex
        bpl .z
        bit SV
        bvc .cur                ; not yet seen: nothing
        lda SV                  ; the land's bar
        and #$03
        tax
        ldy TerSlot,x
        lda #%0111
        jsr BoardPlace
        sta pbuf,y
        lda SV                  ; and, if somebody owns it, the letter
        and #$30
        beq .cur
        ldx #0
        cmp #$20
        bne .o1
        ldx #8
.o1     stx TMP2
        lda PP
        cmp #HOME1
        beq .home
        cmp #HOME2
        beq .home
        lda SV
        and #$0C
        lsr
        lsr
        bpl .g
.home   lda #4
.g      sta TMP                 ; times 5
        asl
        asl
        clc
        adc TMP
        tax
        ldy TMP2
        lda #5
        sta GC
.gl     lda Glyph,x
        jsr BoardPlace
        sta pbuf,y
        inx
        iny
        dec GC
        bne .gl
.cur    lda BLINK
        and #$10
        bne .put
        jsr BoardCur
        cpx PP
        bne .put
        lda #%1111              ; the cursor's bars
        jsr BoardPlace
        sta pbuf+7
.put    jmp PutSq

; BoardPlace: four blocks in A, bit 0 the left one, to where this square's
; column keeps them in its playfield byte. Keeps X and Y.
        SUBROUTINE
BoardPlace
        bit FREV
        bpl .high
        stx TMPX
        tax
        lda Rev4,x
        ldx TMPX
.high   bit FHIGH
        bpl .out
        asl
        asl
        asl
        asl
.out    rts

; BoardText: draw one of the half lines asked for in TD.
        SUBROUTINE
BoardText
        lda TD
        lsr
        bcc .t1
        lda TD                  ; the top line's left half
        and #$FE
        sta TD
        lda #<Status
        ldy #>Status
        ldx #0
        beq .top
.t1     lsr
        bcc .t2
        lda TD                  ; and its right half
        and #$FD
        sta TD
        lda #<(Status+12)
        ldy #>(Status+12)
        ldx #12
.top    sta tptr
        sty tptr+1
        lda #ST_ROW
        jmp .line
.t2     lsr
        bcc .t3
        lda TD                  ; the square's name and its land
        and #$FB
        sta TD
        clc
        lda CX
        adc #"A"
        sta TB
        clc
        lda CY
        adc #"1"
        sta TB+1
        lda #" "
        sta TB+2
        sta TB+3
        jsr BoardCur
        jsr BoardRd
        sta SV
        lda #4                  ; not yet seen
        bit SV
        bvc .land
        lda SV
        and #$03
.land   asl                     ; times 8
        asl
        asl
        tax
        ldy #0
.l8     lda Land8,x
        sta TB+4,y
        inx
        iny
        cpy #8
        bne .l8
        ldx #0
        jmp .tb
.t3     lda TD                  ; what is on it, and whose it is
        and #$F7
        sta TD
        jsr BoardCur
        stx TMP2
        jsr BoardRd
        sta SV
        bit SV
        bvs .seen
        ldx #11                 ; not yet seen
.s12    lda Seen12,x
        sta TB,x
        dex
        bpl .s12
        bmi .right
.seen   lda TMP2
        cmp #HOME1
        beq .home
        cmp #HOME2
        beq .home
        lda SV
        and #$0C
        lsr
        lsr
        bpl .thing
.home   lda #4
.thing  sta TMP                 ; times 5
        asl
        asl
        clc
        adc TMP
        tax
        ldy #0
.l5     lda Thing5,x
        sta TB,y
        inx
        iny
        cpy #5
        bne .l5
        lda SV                  ; the owner, times 7
        and #$30
        lsr
        lsr
        lsr
        lsr
        sta TMP
        asl
        asl
        asl
        sec
        sbc TMP
        tax
        ldy #0
.l7     lda Owner7,x
        sta TB+5,y
        inx
        iny
        cpy #7
        bne .l7
.right  ldx #12
.tb     lda #TB
        sta tptr
        lda #0
        sta tptr+1
        lda #KN_ROW
.line   sta trow
        stx tcol
        lda #12
        sta tlen
        jmp DrawStr
