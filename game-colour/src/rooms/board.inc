; Board: the land, 8 squares by 6, each a picture of playfield blocks, and
; the controls. The rules are in the rules' slice (../game's rules.inc and
; rival.inc), called through FAR. The bars are in theirs (hud.inc), called
; through FART.
;
; The stick moves a cursor from square to square. Fire held and the stick
; left or right moves the marker along the menu, to the action before or
; the next that can be done on the cursor's square. Fire tapped does the
; action, on letting go. RESET goes back to the title screen.
;
; MODE is the rules' own:
;   0  the player's move
;   1  (the rules' menu, which this cartridge leaves at once)
;   2  the turn is used up: the next frame hands over to the other player
;   3  the game is over. RESET starts another
;   4  the game is ending: count player 1's squares
;   5  and player 2's, and name the winner
;   6  the computer is thinking (rival.inc)
;
; The picture is cartridge RAM that ColKernel, in the fixed slice, reads
; line by line. BoardDraw writes one square's share of it.

B_SEED_TICKS    = 26            ; laying out 12 squares, and with no fog marking them seen
B_DRAW_TICKS    = 24            ; drawing one square
B_COL_TICKS     = 14            ; colouring a row of squares' lines
B_OPEN_TICKS    = 48            ; what can be done on a square: the rules count the realm
B_HUD_TICKS     = 40            ; one part of the bars
B_RIVAL_TICKS   = 50            ; the computer's thinking, a square

; Called once when the room is entered.
        SUBROUTINE
BoardInit
        lda RIVAL               ; no tap on the end of the turn is waiting
        and #$BF
        sta RIVAL
        lda #0
        sta SEEDN
        sta QN
        sta SND
        sta MODE
        sta WINNER
        sta MMASK
        sta ACT
        sta FH
        sta FL
        sta LIT
        sta CROW
        sta MPH
        sta CX                  ; the cursor starts on player 1's home, A6
        lda #5
        sta CY
        lda #HB_LOW             ; the display routine may run before BoardSwitches does
        sta hudlow
        lda #NSQUARES
        sta DP
        lda #1
        sta RPT
        sta BLINK
        sta TURN
        sta PLAYER
        lda #NACTS
        sta ACTS
        lda RND                 ; the dice must not be all zeros
        ora RND+1
        bne .dice
        inc RND
.dice   lda #$FF
        sta FRESH
        sta FRESH+1
        sta FSQ
        sta SWLAST
        lda #START_FOOD1
        sta FOOD
        lda #START_FOOD2
        sta FOOD+1
        lda #START_GOLD1
        sta GOLD
        lda #START_GOLD2
        sta GOLD+1
        lda #$80                ; the bars: clear them, and then every part
        sta HDIRT
        jsr DlColClr            ; nothing shows until it is drawn
        lda #0
        sta pcnt
        ldx #2*HUD_N
        jsr HudClr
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
        jsr BoardWr
        ldx #V_LAZY
        jsr BoardWr
        bit SET                 ; with no fog both have seen the whole land
        bpl .fog
        lda #$C0
.fog    dex                     ; (V_ALL)
        jsr BoardWr
        lda #0
        ldx #V_ST+15            ; and the report card's counts start at 0
.st     jsr BoardWr
        dex
        cpx #V_ST
        bcs .st
        rts

; BoardAll: draw the whole board again, and the bars, and ask what can be
; done where the cursor is.
BoardAll
        lda #0
        sta DP
        sta QN
        lda HDIRT
        ora #$7E
        sta HDIRT
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
BoardWork
        cmp #0
        bne .units
        jsr BoardSwitches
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
        bit SET                 ; no fog: both sides have seen the 12 squares just laid out
        bpl .fog
        lda #12
        sta TMP
        ldx SEEDN
.seen   dex
        jsr BoardRd
        ora #$C0
        jsr BoardWr
        dec TMP
        bne .seen
.fog    lda SEEDN
        cmp #NSQUARES
        bcc .units
        jsr BoardAll
.draw   lda QN                  ; squares that changed come first
        beq .full
        TIME_LEFT B_DRAW_TICKS
        bcs .dgo
        rts
.dgo    dec QN
        ldx QN
        lda Q,x
        jsr BoardDraw
        jmp .draw
.full   lda DP                  ; then the whole board, if it is being drawn
        cmp #NSQUARES
        bcs .cols
        TIME_LEFT B_DRAW_TICKS
        bcs .fgo
        rts
.fgo    lda DP
        jsr BoardDraw
        inc DP
        lda DP
        cmp #NSQUARES
        bne .draw
        lda LIT                 ; all drawn for the first time: the colours come on
        bne .draw
        inc LIT
        lda #6
        sta CROW
        bne .draw
.cols   lda CROW                ; then the board's lines' colours, a row of squares a unit
        beq .open
        TIME_LEFT B_COL_TICKS
        bcs .cgo
        rts
.cgo    dec CROW
        ldx CROW
        lda RowTop,x
        clc
        adc #20
        sta TMP                 ; the row's last line
        lda SWLAST              ; 8 for colour, 0 for black and white
        and #$08
        sta GC
        ldx #20
.cl     lda LinePat,x
        ora GC
        tay
        lda Cols,y
        sta pbuf,x
        dex
        bpl .cl
        ldy TMP
        jsr ColPut
        jmp .cols
.open   bit HDIRT               ; then what can be done on the cursor's square
        bvc .hud
        lda MODE
        bne .opened             ; not the player's move: no menu
        TIME_LEFT B_OPEN_TICKS
        bcs .ogo
        rts
.ogo
        FAR RulesOpen
        lda #0                  ; the rules' menu is this cartridge's marker
        sta MODE
.opened lda HDIRT
        and #$BF
        ora #$38
        sta HDIRT
.hud    lda HDIRT               ; then the bars, a part a unit
        beq .rival
        TIME_LEFT B_HUD_TICKS
        bcc .out
        FART HudUnit
        jmp .hud
.rival  lda MODE                ; and then the computer thinks, a square each time,
        cmp #6
        bne .out
        lda FL                  ; once its last move has been seen
        bne .out
        TIME_LEFT B_RIVAL_TICKS
        bcc .out
        FAR RivalStep
        lda MODE
        cmp #6
        bne .did
        lda SCAN                ; still thinking. If it has just explored, which is free, and
        cmp #$FF                ; starts to think again, the cursor may have moved: draw
        beq .lookd
        rts
.did    ldx #V_BSQ              ; it has moved
        jsr BoardRd
        tax
        jsr BoardStat
        lda MSEL
        cmp #6
        beq .all                ; by ending its turn
        ldx #V_NOTE             ; the square flashes if player 1 can see it, or it changed hands
        jsr BoardRd
        and #$40
        bne .flash
        lda MSEL
        cmp #1
        beq .flash
        cmp #5
        bne .quiet
.flash  ldx #V_BSQ
        jsr BoardRd
        sta FSQ
        lda #FLASH_RIVAL
        sta FL
.quiet  lda MSEL
        cmp #5
        bne .tap
        jsr BoardAlarm          ; it took a square of player 1's
        jmp BoardAll
.tap    jsr BoardTap
.all    jmp BoardAll
.out    rts
.lookd  lda #0                  ; it explored: log it
        sta MSEL
        ldx #V_BSQ
        jsr BoardRd
        tax
        jsr BoardLog
        jmp .all

; The switches.
; Left difficulty at A: filled. The board's lines take turns, so a picture
; is lit on every other line. Filled, every other frame is drawn a line
; lower, which lights the lines between. It shimmers on a TV.
; TV type at black and white: greys. The colours are in cartridge RAM, so
; they are written again when a switch moves.
        SUBROUTINE
BoardSwitches
        lda #0
        sta COLUBK
        lda #HB_LOW
        sta hudlow
        bit SWCHB
        bvc .steady
        lda frame
        lsr
        bcc .steady
        dec hudlow
.steady lda SWCHB
        and #$48
        cmp SWLAST
        beq .out
        sta SWLAST
        lda HDIRT               ; the bars' colours,
        ora #$02
        sta HDIRT
        lda LIT                 ; and the board's, if they are on
        beq .out
        lda #6
        sta CROW
.out    rts

; The cursor blinks, a changed square flashes, and a sound ends.
        SUBROUTINE
BoardTick
        inc BLINK
        lda BLINK
        and #$0F
        bne .arm
        jsr BoardQueueCur
.arm    bit RIVAL               ; the end of the turn, tapped once: its marker blinks
        bvc .fl
        lda BLINK
        and #$07
        bne .fl
        lda HDIRT
        ora #$10
        sta HDIRT
.fl     lda FL
        beq .snd
        dec FL
        lda FL
        and #$07
        bne .snd
        lda FSQ
        jsr BoardQueue
.snd    bit RIVAL               ; the sound is off
        bmi .hush
        lda SND
        beq .out
        dec SND
        bne .out
.hush   lda #0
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

; BoardQueueCur: draw the cursor's square again soon.
; BoardQueue: the same for square A. More than the queue holds are let go.
        SUBROUTINE
BoardQueueCur
        jsr BoardCur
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
        lda MODE
        bne .busy
        jmp .browse
.busy   cmp #3
        bne .going
        jmp BoardOver           ; the game is over
.going  cmp #6
        beq .done               ; the computer is thinking
        cmp #2
        bne .count
        ldx #V_XPL              ; the turn is over. First it is counted for the report card,
        jsr BoardRd
        cmp #2
        bcs .next
        jmp BoardTurnStat
.next   ldx #V_LAZY             ; and if nothing was done in it, was there anything to do?
        jsr BoardRd
        tay
        beq .pass
        FAR RulesLazy
        rts
.pass   FAR RulesNext           ; and a frame later it is the other player's
        jmp BoardAll
.count  cmp #4
        bne .count2
        FAR RulesCount1
        ldx #V_INC              ; what player 1's land gave a turn at the end, for the card
.inc    lda TFOOD
        jsr BoardWr
        inx
        inx
        lda TGOLD
        jmp BoardWr
.count2 FAR RulesCount2
        lda #0                  ; the tune starts, and the move's own sound is over
        sta SCAN
        sta BSC
        sta SND
        jsr BoardAll
        ldx #V_INC+1
        bne .inc

.browse bit btn                 ; fire held, and the stick pushed left or right: the
        bpl .up                 ; action before or the next. Fire let go with no push
        lda FH                  ; between: do the action
        bne .held
        inc FH
.held   lda joyNew
        and #$C0
        beq .ret
        asl                     ; carry: right
        lda #2
        sta FH
        jmp BoardStepAct
.up     lda FH
        beq .stick
        ldx #0
        stx FH
        cmp #1
        bne .ret
        jmp BoardAct
.stick  lda joy
        bne .push
        lda #1                  ; nothing pushed
        sta RPT
.ret    rts
.push   lda joyNew
        bne .first
        dec RPT                 ; held: move again after a wait
        beq .again
        rts
.again  lda #6
        bne .move
.first  lda #16
.move   sta RPT
        jsr BoardDisarm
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
.nu     lda #1                  ; show the cursor at once where it lands,
        sta BLINK
        lda HDIRT               ; and ask what can be done there
        ora #$40
        sta HDIRT
        jmp BoardQueueCur

BoardBit .byte $01, $02, $04, $08, $10, $20, $40, $80

; BoardStepAct: the marker moves to the next action the menu offers (carry
; set) or the one before (carry clear). Ending the turn is always offered.
        SUBROUTINE
BoardStepAct
        lda #1
        bcs .d
        lda #$FF
.d      sta TMPX
        jsr BoardDisarm
        ldx ACT
.n      txa
        clc
        adc TMPX
        bpl .p
        lda #6
.p      cmp #7
        bcc .ok
        lda #0
.ok     tax
        lda MMASK
        and BoardBit,x
        beq .n
        stx ACT
        lda HDIRT
        ora #$18
        sta HDIRT
        jmp BoardTap

; BoardAct: fire, tapped. Do the action the marker is under, if the menu
; offers it.
        SUBROUTINE
BoardAct
        bit HDIRT               ; the cursor has just moved: the menu is not this square's yet
        bvs .out
        ldx ACT
        lda MMASK
        and BoardBit,x
        beq BoardNo
        cpx #6                  ; the end of the turn takes two taps: the first makes its marker
        bne .do                 ; blink, and moving the cursor or the marker takes it back
        lda RIVAL
        eor #$40
        sta RIVAL
        and #$40
        beq .do
        lda HDIRT
        ora #$10
        sta HDIRT
        jmp BoardTap
.do     stx MSEL
        lda RND                 ; when the button is let go shakes the computer's dice
        eor BLINK
        sta RND
        ora RND+1
        bne .shook
        inc RND
.shook
        FAR RulesApply
        jsr BoardCur
        jsr BoardStat
        lda MSEL
        beq .tap                ; exploring changes no one square
        cmp #6
        beq .tap
        jsr BoardCur
        sta FSQ                 ; the square flashes
        lda #FLASH
        sta FL
.tap    jsr BoardTap
        jmp BoardAll
.out    rts

; BoardDisarm: a tap on the end of the turn is taken back. Keeps carry.
BoardDisarm
        lda RIVAL
        and #$BF
        sta RIVAL
        lda HDIRT
        ora #$10
        sta HDIRT
        rts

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
        jmp BoardVol

; BoardNo: a low note: not here.
BoardNo lda #6
        sta AUDC0
        lda #24
        sta AUDF0
        lda #10
        sta SND
        lda #6
        jmp BoardVol

; BoardAlarm: the sound of a square lost to the computer.
BoardAlarm
        lda #6
        sta AUDC0
        lda #22
        sta AUDF0
        lda #14
        sta SND
        lda #8
        jmp BoardVol

; BoardVol: the volume A, unless the sound is off.
        SUBROUTINE
BoardVol
        bit RIVAL
        bmi .off
        sta AUDV0
.off    rts

; BoardDraw: write square A's 21 lines, with the cursor's bars if it is
; there and showing. Land player 1 has not seen is dark until the game is
; over; a square of player 2's there shows as a block.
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
        lsr
        lsr
        lsr
        tax
        lda RowTop,x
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
        ldx #20
        lda #0
.z      sta pbuf,x
        dex
        bpl .z
        lda PP                  ; a square that has just changed flashes:
        cmp FSQ                 ; dark for 8 frames, lit for 8
        bne .show
        lda FL
        and #$08
        bne .cur
.show   lda SV
        and #$30
        sta OW                  ; the owner
        bit SV
        bvs .seen
        lda MODE
        cmp #3
        beq .seen
        lda OW                  ; not yet seen: a block, if it is player 2's
        cmp #$20
        bne .cur
        lda #5
        bne .g
.seen   lda SV                  ; the land's bar, two lines
        and #$03
        tax
        ldy LandLine,x
        lda #%0111
        jsr BoardPlace
        sta pbuf,y
        sta pbuf+1,y
        lda OW                  ; and, if somebody owns it, the picture
        beq .cur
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
        ldy #1                  ; player 1's lines are the odd ones,
        lda OW
        cmp #$20
        bne .o1
        iny                     ; player 2's the even
.o1     lda #5
        sta GC
.gl     lda Glyph,x
        jsr BoardPlace
        sta pbuf,y
        inx
        iny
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
        sta pbuf
        sta pbuf+19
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

; ---- The report card (card.inc shows it). The counts are in the board's RAM
; bank from V_ST: eight for player 1, then player 2's.

; BoardBump: one more of count A (ST_...) for the player whose turn it is.
        SUBROUTINE
BoardBump
        ldx PLAYER
        dex
        beq .p1
        ora #8
.p1     clc
        adc #V_ST
        tax
        jsr BoardRd
        clc
        adc #1
        jmp BoardWr

; BoardStat: count choice MSEL, which the player has just made on square X, and log it.
        SUBROUTINE
BoardStat
        jsr BoardLog
        lda MSEL
        cmp #5
        bne .n5
        lda #ST_TOOK
        bne BoardBump
.n5     cmp #6
        beq .idle
        cmp #2
        beq .site
        cmp #3
        bne .out
.site   sbc #2                  ; (carry set) 0 a farm, 1 a mine: and the land that gives it double
        sta TMP
        asl
        adc #ST_FARM
        jsr BoardBump
        ldx TMPX
        jsr BoardRd
        and #$03
        cmp TMP
        bne .out
        lda TMP
        asl
        adc #ST_FRICH
        bne BoardBump
.idle   lda #NSQUARES           ; the turn ended with nothing done. Was there something to do?
        ldx #V_LAZY             ; RulesLazy asks, a few squares a frame
        jmp BoardWr
.out    rts

; BoardLog: choice MSEL, made on square X, goes into the log the report is
; made of. Keeps the square in TMPX.
        SUBROUTINE
BoardLog
        stx TMPX
        lda TURN
        asl
        adc PLAYER              ; (carry clear) 3 for the first turn, and one more for each
        sta TMP
        ldx #V_LAST
        jsr BoardWr
        lda TMPX
        ldy MSEL
        beq .look
        cpy #6
        bcc .did
        lda #0                  ; nothing done
        beq .move
.did    adc LogWhat-1,y         ; (carry clear)
.move   pha
        lda TMP
        clc
        adc #L_MOVE-3
        tax
        pla
        jsr BoardWr
        ldx #V_XPL              ; and if there was no look round first, was there anything to find?
        jsr BoardRd
        lsr
        bcs .out
        ldx #V_ALL
        jsr BoardRd
        ldy PLAYER
        and BoardSee-1,y
        beq .none
        lda #$80
        bne .look
.none   lda #$40
.look   pha
        lda TMP
        clc
        adc #L_LOOK-3
        tax
        pla
        jmp BoardWr
.out    rts
LogWhat .byte 1, 49, 97, 145, 193

; BoardTurnStat: the turn that is ending had a look round, or it had none
; though something is still unseen. A is V_XPL's byte: 1 for a look. And
; which players have seen the whole land now, for the turn to come.
        SUBROUTINE
BoardTurnStat
        pha
        ora #2                  ; counted
        jsr BoardWr
        lda #$C0
        sta TMP
        ldx #NSQUARES-1
.s      jsr BoardRd
        and TMP
        sta TMP
        beq .e
        dex
        bpl .s
.e      lda TMP
        ldx #V_ALL
        jsr BoardWr
        pla
        beq .none
        lda #ST_LOOK
        jmp BoardBump
.none   ldy PLAYER
        lda BoardSee-1,y
        and TMP
        bne .out
        lda #ST_MISS
        jmp BoardBump
.out    rts
BoardSee .byte $40, $80

; BoardOver: the game is over. Its tune plays, and fire brings the menu: the
; stores go to the board's RAM for the report card, and WINNER's top bit
; tells the title's room.
        SUBROUTINE
BoardOver
        ldx SCAN                ; the tune: a note every TUNE_FRAMES frames
        cpx #TUNE_NOTES
        bcs .fire
        dec BSC
        bpl .fire
        lda #TUNE_FRAMES-1
        sta BSC
        inc SCAN
        lda WINNER              ; rising for the winner. Falling if the computer won;
        and #$03                ; and for nobody, two notes the same
        tay
        beq .tune
        ldy #1
        cmp #2
        bne .tune
        lda SET
        and #$03
        cmp #$02
        beq .tune               ; player 2 is a person
        ldy #2
.tune   txa
        clc
        adc TuneAt,y
        tay
        lda Tune,y
        beq .rest
        sta AUDF0
        lda #12
        sta AUDC0
        lda #8
        jsr BoardVol
        jmp .fire
.rest   sta AUDV0
.fire   bit btnNew
        bpl .out
        lda FOOD
        ldx #V_END
        jsr BoardWr
        lda FOOD+1
        inx
        jsr BoardWr
        lda GOLD
        inx
        jsr BoardWr
        lda GOLD+1
        inx
        jsr BoardWr
        lda WINNER
        ora #$80
        sta WINNER
        lda #ROOM_TITLE
        sta nextroom
.out    rts
TUNE_NOTES      = 5
TUNE_FRAMES     = 9
TuneAt  .byte 0, 5, 10
Tune    .byte 19, 19, 0, 0, 0   ; nobody: C C
        .byte 19, 15, 11, 9, 0  ; the winner: C E A, high C
        .byte 15, 17, 19, 0, 0  ; the loser: E D C
