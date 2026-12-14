; Board: the land, 8 squares by 6, each a picture of 12 dots by 10.
; The stick moves a cursor from square to square. Fire gives the square to
; the next owner. SELECT puts the next thing on it. RESET lays the sample
; position out again.
;
; Twelve dots are a byte and a half, so squares are drawn two at a time: a
; pair is three whole bytes across. Pair p holds squares 2p and 2p+1.

B_SEED_TICKS    = 12            ; laying out 12 squares
B_DRAW_TICKS    = 37            ; drawing one pair: 34.4 ticks at most, measured by run_rom.py, and 2 to spare

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
BoardInit
        lda #0
        sta SEEDN
        sta QN
        sta SND
        sta TD
        sta CX                  ; the cursor starts on your home, A6
        lda #5
        sta CY
        lda #24
        sta DP
        lda #1
        sta RPT
        sta BLINK
        sta FOG                 ; no switch reads as this, so the first read draws the board
        rts

; BoardAll: draw the whole board again, and its text.
BoardAll
        lda #0
        sta DP
        sta QN
        lda #$0F
        sta TD
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
BoardWork
        cmp #0
        bne .units
        jsr BoardSwitches
        jsr BoardInput
        jsr BoardTick
.units  lda SEEDN               ; first the sample position, 12 squares a unit
        cmp #NSQUARES
        bcs .draw
        TIME_LEFT B_SEED_TICKS
        bcc .out
        jsr BoardSeed
        jmp .units
.draw   lda QN                  ; pairs that changed come first
        beq .full
        TIME_LEFT B_DRAW_TICKS
        bcc .out
        dec QN
        ldx QN
        lda Q,x
        jsr BoardDrawPair
        jmp .draw
.full   lda DP                  ; then the whole board, if it is being drawn
        cmp #24
        bcs .text
        TIME_LEFT B_DRAW_TICKS
        bcc .out
        lda DP
        jsr BoardDrawPair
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
        lda #12
        sta TMP
.l      ldx SEEDN
        lda Sample,x
        jsr BoardWr
        inc SEEDN
        dec TMP
        bne .l
        rts

; The console's switches. TV type: colour is light on black, black and white
; is ink on paper. Left difficulty: B is scanlines, A is flicker. Right
; difficulty: B hides the land you have not seen, A shows everything.
        SUBROUTINE
BoardSwitches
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
        lda SWCHB
        and #$80
        cmp FOG
        beq .same
        sta FOG
        jsr BoardAll
.same   rts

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

; BoardQueueCur: draw the cursor's pair again soon.
; BoardQueue: the same for pair A. More than the queue holds are let go.
        SUBROUTINE
BoardQueueCur
        lda CY
        asl
        asl
        sta TMP
        lda CX
        lsr
        ora TMP
BoardQueue
        ldx QN
        cpx #Q_SIZE
        bcs .no
        sta Q,x
        inc QN
.no     rts

; BoardCur: X = the cursor's square.
        SUBROUTINE
BoardCur
        lda CY
        asl
        asl
        asl
        ora CX
        tax
        rts

; The controls.
        SUBROUTINE
BoardInput
        lda SEEDN
        cmp #NSQUARES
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
        and #$02                ; SELECT: the next thing on the square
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

; BoardNextOwner: nobody, you, the rival. A square given back to nobody
; loses what was built on it. The home squares stay as they are.
        SUBROUTINE
BoardNextOwner
        jsr BoardCur
        cpx #HOME1
        beq BoardNo
        cpx #HOME2
        beq BoardNo
        jsr BoardRd
        sta SV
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

; BoardNextThing: plain, hill, wood, water, a farm, a mine, a fort, not yet
; seen, and round again.
        SUBROUTINE
BoardNextThing
        jsr BoardCur
        cpx #HOME1
        beq BoardNo
        cpx #HOME2
        beq BoardNo
        jsr BoardRd
        sta SV
        and #$40
        bne .seen
        lda SV                  ; not yet seen: plain, and seen
        and #$B0
        ora #$40
        bne BoardChanged
.seen   lda SV
        and #$0C
        beq .land
        cmp #$0C
        beq .hide
        clc                     ; a farm or a mine: the next building
        adc #$04
        sta TMP
        lda SV
        and #$F3
        ora TMP
        bne BoardChanged
.hide   lda SV                  ; a fort: not yet seen
        and #$B3
        jmp BoardChanged
.land   lda SV
        and #$03
        cmp #$03
        beq .farm
        inc SV                  ; the next land
        lda SV
        bne BoardChanged
.farm   lda SV                  ; water: a farm, on plain
        and #$F0
        ora #$04
        bne BoardChanged

; BoardTile: A = the tile square X shows. Leaves the square's byte in SV.
        SUBROUTINE
BoardTile
        stx TMP
        jsr BoardRd
        sta SV
        bit FOG
        bmi .seen               ; the switch shows everything
        and #$40
        bne .seen
        lda #24                 ; not yet seen
        rts
.seen   lda SV
        and #$30
        lsr                     ; the owner, times 8
        sta OW
        ldx TMP
        cpx #HOME1
        beq .home
        cpx #HOME2
        beq .home
        lda SV
        and #$0C
        beq .land
        lsr
        lsr
        clc
        adc #3                  ; 4, 5, 6: farm, mine, fort
        bne .add
.land   lda SV
        and #$03
        bpl .add
.home   lda #7
.add    ora OW
        rts

; BoardDrawPair: draw pair A, squares 2A and 2A+1, with the cursor's ring if
; it is on one of them and showing.
        SUBROUTINE
BoardDrawPair
        sta PP
        asl
        tax
        jsr BoardTile
        tax
        lda TileLo,x
        sta pA
        clc
        adc #10
        sta pA1
        lda TileHi,x
        sta pA+1
        adc #0
        sta pA1+1
        lda PP
        asl
        tax
        inx
        jsr BoardTile
        tax
        lda TileLo,x
        sta pB
        clc
        adc #10
        sta pB1
        lda TileHi,x
        sta pB+1
        adc #0
        sta pB1+1
        ldy #9
.row    lda (pA),y              ; the left square's first 8 dots
        sta pbuf,y
        lda (pB),y              ; the right square's first 4 go beside the left's last 4
        sta TMP
        lsr
        lsr
        lsr
        lsr
        ora (pA1),y
        sta pbuf+10,y
        lda (pB1),y             ; and its last 8 make the third byte
        lsr
        lsr
        lsr
        lsr
        sta T2
        lda TMP
        asl
        asl
        asl
        asl
        ora T2
        sta pbuf+20,y
        dey
        bpl .row
        lda BLINK               ; the cursor
        and #$10
        bne .put
        lda CY
        asl
        asl
        sta TMP
        lda CX
        lsr
        ora TMP
        cmp PP
        bne .put
        ldy #9
        lda CX
        lsr
        bcs .right
.left   lda pbuf,y
        eor CurL0,y
        sta pbuf,y
        lda pbuf+10,y
        eor CurL1,y
        sta pbuf+10,y
        dey
        bpl .left
        bmi .put
.right  lda pbuf+10,y
        eor CurR1,y
        sta pbuf+10,y
        lda pbuf+20,y
        eor CurR2,y
        sta pbuf+20,y
        dey
        bpl .right
.put    lda PP
        and #$03
        sta TMP
        asl
        adc TMP                 ; the pair's first column: 0, 3, 6 or 9
        tax
        lda PP
        lsr
        lsr
        tay
        lda BoardTop,y
        tay
        jmp PutSquares

BoardTop .byte 79, 69, 59, 49, 39, 29   ; each row of squares' top, as the kernel counts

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
        ldx #32                 ; NOT YET
        bit FOG
        bmi .seen
        and #$40
        beq .land
.seen   lda SV
        and #$03
        asl
        asl
        asl
        tax
.land   ldy #0
.l8     lda Land8,x
        sta TB+4,y
        inx
        iny
        cpy #8
        bne .l8
        ldx #0
        beq .tb
.t3     lda TD                  ; what is built on it, and whose it is
        and #$F7
        sta TD
        jsr BoardCur
        stx TMP
        jsr BoardRd
        sta SV
        bit FOG
        bmi .seen3
        and #$40
        bne .seen3
        lda #<Seen12            ; SEEN, to finish NOT YET
        sta tptr
        lda #>Seen12
        sta tptr+1
        ldx #12
        bne .bottom
.seen3  lda SV
        and #$0C
        lsr
        lsr
        ldx TMP
        cpx #HOME1
        beq .home
        cpx #HOME2
        bne .thing
.home   lda #4
.thing  sta TMP                 ; times 5
        asl
        asl
        adc TMP
        tax
        ldy #0
.l5     lda Thing5,x
        sta TB,y
        inx
        iny
        cpy #5
        bne .l5
        lda SV
        and #$30
        lsr
        lsr
        lsr
        lsr
        sta TMP                 ; times 7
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
        ldx #12
.tb     lda #TB
        sta tptr
        lda #0
        sta tptr+1
.bottom lda #KN_ROW
.line   sta trow
        stx tcol
        lda #12
        sta tlen
        jmp DrawStr
