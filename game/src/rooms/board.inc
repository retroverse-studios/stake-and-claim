; Board: the land, 8 squares by 6, each a picture of 12 dots by 10, and the
; controls. The rules and the text are in the rules' slice (rules.inc,
; text.inc), called through FAR.
;
; MODE says what the stick and the button do:
;   0  moving the cursor. Fire opens the menu for the square
;   1  the menu. Up and down choose, fire does it, left or right goes back
;   2  the turn is used up: the next frame hands over to the other player
;   3  the game is over. RESET starts another
;   4  the game is ending: count player 1's squares
;   5  and player 2's, and name the winner
;   6  the computer is thinking (rival.inc)
;
; RESET goes back to the title screen, where player 2 and the land are
; chosen. As a game starts the bottom line says which, until the stick or
; the button is touched.
;
; Twelve dots are a byte and a half, so squares are drawn two at a time: a
; pair is three whole bytes across. Pair p holds squares 2p and 2p+1.

B_SEED_TICKS    = 12            ; laying out 12 squares
B_DRAW_TICKS    = 37            ; drawing one pair: 34.4 ticks at most in the look test, and 2 to spare
B_TEXT_TICKS    = TEXT_TICKS+10 ; half a line of text, and getting it ready
B_RIVAL_TICKS   = 50            ; the computer's thinking, a square
B_BAR_TICKS     = 30            ; the bar under the board

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
BoardInit
        lda #0
        sta SEEDN
        sta QN
        sta SND
        sta TD
        sta MODE
        sta WINNER
        sta CX                  ; the cursor starts on player 1's home, A6
        lda #5
        sta CY
        lda #24
        sta DP
        lda #1
        sta RPT
        sta BLINK
        sta TURN
        sta PLAYER
        lda #NACTS
        sta ACTS
        lda SET                 ; say who player 2 is
        ora #$80
        sta SET
        lda RND                 ; the dice must not be all zeros
        ora RND+1
        bne .dice
        inc RND
.dice   lda #$FF
        sta FRESH
        sta FRESH+1
        lda #START_FOOD1
        sta FOOD
        lda #START_FOOD2
        sta FOOD+1
        lda #START_GOLD1
        sta GOLD
        lda #START_GOLD2
        sta GOLD+1
        lda #1                  ; each realm holds its home
        ldx #V_CNT1
        jsr BoardWr
        inx
        jsr BoardWr
        lda #0                  ; and the computer has done nothing yet,
        inx
        jsr BoardWr
        inx                     ; and nobody has explored this turn
        inx
        jmp BoardWr

; BoardAll: draw the whole board again, and its text.
BoardAll
        lda #0
        sta DP
        sta QN
        lda #$1F
        sta TD
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
BoardWork
        cmp #0
        bne .units
        jsr Switches
        jsr BoardInput
        jsr BoardTick
.units  lda SEEDN               ; first the opening position, 12 squares a unit
        cmp #NSQUARES
        bcs .draw
        TIME_LEFT B_SEED_TICKS
        bcs .seed
        rts
.seed
        FART SeedUnit
        lda SEEDN
        cmp #NSQUARES
        bcc .units
        jsr BoardAll
.draw   lda QN                  ; pairs that changed come first
        beq .full
        TIME_LEFT B_DRAW_TICKS
        bcs .dgo
        rts
.dgo
        dec QN
        ldx QN
        lda Q,x
        jsr BoardDrawPair
        jmp .draw
.full   lda DP                  ; then the whole board, if it is being drawn
        cmp #24
        bcs .text
        TIME_LEFT B_DRAW_TICKS
        bcs .fgo
        rts
.fgo    lda DP
        jsr BoardDrawPair
        inc DP
        jmp .draw
.text   lda TD                  ; then the bar under the board
        and #$10
        beq .words
        TIME_LEFT B_BAR_TICKS
        bcc .out
        lda TD
        and #$EF
        sta TD
        jsr BoardBar
.words  lda MODE                ; then the text, half a line a unit, once the game stands still
        cmp #2
        beq .out
        cmp #4
        beq .out
        cmp #5
        beq .out
        lda TD
        beq .rival
        TIME_LEFT B_TEXT_TICKS
        bcc .out
        FART TextUnit
        jmp .words
.rival  lda MODE                ; and then the computer thinks, a square each time
        cmp #6
        bne .out
        TIME_LEFT B_RIVAL_TICKS
        bcc .out
        FAR RivalStep
        lda MODE
        cmp #6
        beq .out
        lda MSEL                ; it has moved
        cmp #5
        bne .tap
        jsr BoardAlarm          ; and taken a square of player 1's
        jmp BoardAll
.tap    jsr BoardTap
        jmp BoardAll
.out    rts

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

; The controls.
        SUBROUTINE
BoardInput
        lda SEEDN
        cmp #NSQUARES
        bcs .go
.done   rts
.go     lda btnNew
        and #$01                ; RESET
        beq .noreset
        lda #ROOM_TITLE         ; back to the title screen, with its choices as they were
        sta nextroom
        rts
.noreset
.nosel  lda MODE
        bne .notbrowse
        jmp .browse
.notbrowse
        cmp #1
        beq .menu
        cmp #3
        beq .done               ; the game is over
        cmp #6
        beq .done               ; the computer is thinking
        cmp #2
        bne .count
        FAR RulesNext           ; the other player's turn
        jmp BoardAll
.count  cmp #4
        bne .count2
        FAR RulesCount1
        rts
.count2 FAR RulesCount2
        jmp BoardAll

.menu   lda btnNew
        bpl .mstick
        lda RND                 ; when the button is pressed shakes the computer's dice
        eor BLINK
        sta RND
        ora RND+1
        bne .shook
        inc RND
.shook  lda MSEL                ; fire: do what the bottom line says
        cmp #7
        beq .back
        FAR RulesApply
        jsr BoardTap
        jmp BoardAll
.mstick lda joyNew
        bne .pushed
        rts
.pushed
        and #$C0
        beq .updown
.back   lda #0                  ; left or right, or BACK: the cursor again
        sta MODE
        jmp BoardNamed
.updown lda joyNew
        and #$20
        beq .up
        ldx MSEL                ; down: the next choice offered, round to the first
.dn     inx
        cpx #8
        bcc .dn1
        ldx #0
.dn1    lda MMASK
        and BoardBit,x
        beq .dn
        stx MSEL
        jmp BoardNamed
.up     ldx MSEL                ; up: the one before
.up1    dex
        bpl .up2
        ldx #7
.up2    lda MMASK
        and BoardBit,x
        beq .up1
        stx MSEL
        jmp BoardNamed

.browse lda joy                 ; the first touch takes the notice off the bottom line
        ora btnNew
        beq .quiet
        lda SET
        and #$7F
        sta SET
        lda #0                  ; and what the computer did
        ldx #V_NOTE
        jsr BoardWr
.quiet  lda btnNew
        bpl .stick
        FAR RulesOpen           ; fire: what can be done here?
        jmp BoardNamed
.stick  lda joy
        bne .push
        lda #1                  ; nothing pushed
        sta RPT
        rts
.push   lda joyNew
        bne .first
        dec RPT                 ; held: move again after a wait
        bne .done2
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
        ora #$0C                ; the bottom line
        sta TD
.done2  rts

BoardBit .byte $01, $02, $04, $08, $10, $20, $40, $80

; BoardTap: the sound of a move.
        SUBROUTINE
BoardTap
        lda #8
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        sta SND
        lda #6
        sta AUDV0
        rts

; BoardAlarm: the sound of a square lost to the computer.
BoardAlarm
        lda #6
        sta AUDC0
        lda #22
        sta AUDF0
        lda #14
        sta SND
        lda #8
        sta AUDV0
        rts

; BoardBar: the bar under the board. Player 1's squares grow from the left,
; solid, two dots a square. Player 2's grow from the right, every other dot,
; as the broken border of their squares is. The dark between is land nobody
; holds. A byte of the picture is four squares wide.
        SUBROUTINE
BoardBar
        ldx #V_CNT1
        jsr BoardRd
        sta R1
        inx
        jsr BoardRd
        sta R2
        ldx #0
.l      ldy #4                  ; from the left: up to four squares a byte
        lda R1
        cmp #4
        bcs .lfull
        tay
.lfull  lda BarL,y
        sta pbuf,x
        sty TMP
        lda R1
        sec
        sbc TMP
        sta R1
        inx
        cpx #12
        bne .l
        ldx #11
.r      ldy #4                  ; and from the right
        lda R2
        cmp #4
        bcs .rfull
        tay
.rfull  lda BarR,y
        ora pbuf,x
        sta pbuf,x
        sty TMP
        lda R2
        sec
        sbc TMP
        sta R2
        dex
        bpl .r
        jmp PutBar

BarL    .byte $00, $C0, $F0, $FC, $FF
BarR    .byte $00, $01, $05, $15, $55

; BoardTile: A = the tile square X shows. Land not yet seen is hidden until
; the game is over.
        SUBROUTINE
BoardTile
        stx TMP
        jsr BoardRd
        sta SV
        and #$40
        bne .seen
        lda MODE
        cmp #3
        beq .seen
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
