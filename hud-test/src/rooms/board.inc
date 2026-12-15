; Board: the land, 8 squares by 6, each a letter of playfield blocks, with
; bars above and below it. The stick moves a cursor from square to square.
; SELECT chooses the next action. Fire does it to the cursor's square, if
; the player whose turn it is can pay. RESET starts again.
; The picture is made of cartridge RAM that ColKernel, in the fixed slice,
; reads line by line: 512 bytes for the board, of which BoardDraw writes
; one square's share, and 180 for the bars.

B_SEED_TICKS    = 12            ; laying out 8 squares
B_DRAW_TICKS    = 28            ; drawing one square
H_TICKS         = 34            ; drawing one part of the bars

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
        lda #0
        sta ACT
        sta WHO
        sta FL
        lda #1
        sta RPT
        sta BLINK
        lda #$FF
        sta FSQ
        sta BWLAST
        sta FLAST
        lda #HB_LOW             ; the display routine may run before BoardSwitches does
        sta hudlow
        lda #0
        sta shiftf
        sta MPH
        lda #TURNS
        sta TURN
        ldx #3
.st     lda Start,x
        sta STF,x
        dex
        bpl .st
        lda #$FF                ; every part of the bars
        sta HDIRT
        lda #6*HUD_N            ; no lines and no colour yet,
        sta pcnt
        ldx #9*HUD_N
        jsr HudClr
        ldx #NSQ+7*HUD_N-1      ; then each band's lines
.hl     lda HudLines-[NSQ+6*HUD_N],x
        jsr BoardWr
        dex
        cpx #NSQ+6*HUD_N-1
        bne .hl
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
.text   lda HDIRT               ; then the bars, a part a unit
        beq .out
        TIME_LEFT H_TICKS
        bcc .out
        jsr HudUnit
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

; The switches, and the colours. The board is dark until it has all been
; drawn once.
; Left difficulty at A: filled. The board's lines take turns, so a picture
; is lit on every other line. Filled, every other frame is drawn a line
; lower, which lights the lines between. It shimmers on a TV.
; TV type at black and white: greys. The bars' colours are in cartridge
; RAM, so they are asked for again when the switch moves.
        SUBROUTINE
BoardSwitches
        lda #0
        sta COLUBK
        sta shiftf
        lda #HB_LOW
        sta hudlow
    IFNCONST SHOT_FILLED        ; (a build for a picture can fix a switch)
        bit SWCHB
        bvc .steady
    ENDIF
        lda frame
        lsr
        bcc .steady
        ror shiftf
        dec hudlow
.steady lda SWCHB
        and #$08
    IFCONST SHOT_BW
        lda #0
    ENDIF
        cmp BWLAST
        beq .same
        sta BWLAST
        lda HDIRT
        ora #$03
        sta HDIRT
.same   lda SWCHB               ; the menu's dark lines are lit when the picture is filled
        and #$40
    IFCONST SHOT_FILLED
        lda #$40
    ENDIF
        cmp FLAST
        beq .samef
        sta FLAST
        lda HDIRT
        ora #$02
        sta HDIRT
.samef  ldy #6
        lda BWLAST
        bne .col
        ldy #13
.col    ldx #6
.l      lda DP
        cmp #NSQ
        lda #0
        bcc .set
        lda Cols,y
.set    sta colW,x
        dey
        dex
        bpl .l
        rts

; The cursor blinks, a changed square flashes, and a sound ends.
        SUBROUTINE
BoardTick
        inc BLINK
        lda BLINK
        and #$0F
        bne .fl
        jsr BoardQueueCur
.fl     lda FL
        beq .snd
        dec FL
        lda FL
        and #$07
        bne .snd
        lda FSQ
        jsr BoardQueue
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
        and #$02                ; SELECT: the next action
        beq .nosel
        jmp BoardNextAct
.nosel  lda btnNew
        bpl .stick
        jmp BoardAct            ; fire: do it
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
        lda HDIRT               ; the price and the menu are this square's
        ora #$68
        sta HDIRT
        rts

; BoardNextAct: SELECT. The marker moves to the next action that can be
; done here. Ending the turn always can.
        SUBROUTINE
BoardNextAct
.n      inc ACT
        lda ACT
        cmp #7
        bcc .ok
        lda #0
        sta ACT
.ok     ldx ACT
        jsr Legal
        bcc .n
        lda HDIRT
        ora #$18
        sta HDIRT
        jmp BoardTap

; Price: action X's price on the cursor's square, to HPA, and what it is
; paid in to HPC. Leaves the action in LA, the square in TMP2 and its byte
; in SV.
        SUBROUTINE
Price   stx LA
        jsr BoardCur
        stx TMP2
        jsr BoardRd
        sta SV
        ldx LA
        lda ActCur,x
        sta HPC
        lda ActCost,x
        sta HPA
        cpx #4
        bne .out
        lda SV                  ; an attack: 2 more into a wood,
        and #$03
        cmp #$02
        bne .nw
        inc HPA
        inc HPA
.nw     lda SV                  ; and 6 more against a fort
        and #$0C
        cmp #$0C
        bne .out
        lda HPA
        clc
        adc #6
        sta HPA
.out    rts

; PayX: X = which store pays: the player's food, or two on, their gold.
PayX    lda HPC
        asl
        ora WHO
        tax
        rts

; Legal: can action X be done on the cursor's square, and paid for? Carry
; set if so, with what the square becomes in NV, and Price's answers.
; tools/hud.py, result(), is the same rules.
        SUBROUTINE
Legal   cpx #6
        bne .sq
        sec                     ; ending the turn
        rts
.sq     jsr Price
        jsr PayX                ; can the player pay?
        lda STF,x
        cmp HPA
        bcc .no
        ldx WHO
        lda SV
        and #$30
        sta TMP                 ; the owner
        lda LA
        beq .claim
        cmp #4
        beq .attack
        bcs .explore
        lda TMP                 ; a farm, mine or fort: on your own square, not the home,
        cmp WhoOwn,x
        bne .no
        jsr .home
        beq .no
        lda LA
        asl
        asl
        sta TMP
        lda SV
        and #$0C
        cmp TMP                 ; and not what is there already
        beq .no
        lda SV
        and #$F3
        ora TMP
        bne .yes
.no     clc
        rts
.claim  bit SV                  ; land that is seen and nobody's
        bvc .no
        lda TMP
        bne .no
        lda SV
        ora WhoOwn,x
        bne .yes
.attack lda TMP                 ; the other player's, not the home
        beq .no
        cmp WhoOwn,x
        beq .no
        jsr .home
        beq .no
        lda SV
        and #$C3
        ora WhoOwn,x
        bne .yes
.explore
        bit SV                  ; land not yet seen
        bvs .no
        lda SV
        ora #$40
.yes    sta NV
        sec
        rts
.home   lda TMP2                ; Z set if the square is a home
        cmp #HOME1
        beq .h
        cmp #HOME2
.h      rts

; BoardAct: fire.
        SUBROUTINE
BoardAct
        ldx ACT
        cpx #6
        bne .sq
        jmp BoardEndTurn
.sq     jsr Legal
        bcc BoardNo
        jsr PayX                ; pay
        lda STF,x
        sec
        sbc HPA
        sta STF,x
        ldx TMP2
        stx FSQ                 ; the square flashes
        lda #FLASH
        sta FL
        lda HDIRT
        ora #$6C
        sta HDIRT
        lda NV
        jsr BoardWr
        jsr BoardQueueCur
BoardTap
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

; BoardEndTurn: the other player's turn. After player 2's, a turn is gone.
; The player whose turn starts gets food and gold.
        SUBROUTINE
BoardEndTurn
        lda WHO
        eor #1
        sta WHO
        bne .in
        dec TURN
        bne .in
        lda #TURNS
        sta TURN
.in     ldx WHO
        jsr .add                ; food, then gold, two on
        inx
        inx
        jsr .add
        lda HDIRT
        ora #$6E
        sta HDIRT
        jmp BoardTap
.add    lda STF,x
        clc
        adc #INCOME
        cmp #STORE_MAX+1
        bcc .f
        lda #STORE_MAX
.f      sta STF,x
        rts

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
        lda PP                  ; a square that has just changed flashes:
        cmp FSQ                 ; dark for 8 frames, lit for 8
        bne .show
        lda FL
        and #$08
        bne .cur
.show   bit SV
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

; HudUnit: draw one of the parts of the bars asked for in HDIRT.
        SUBROUTINE
HudUnit lda HDIRT
        bpl .menu
        and #$7F                ; clear the six playfield bytes of every band
        sta HDIRT
        lda #0
        sta pcnt
        ldx #6*HUD_N
        jmp HudClr
.menu   and #$40
        beq .menu2
        lda HDIRT               ; which actions can be done here: the menu's letters that show
        and #$BF
        sta HDIRT
        lda #0
        sta MM
        sta MM+1
        sta MM+2
        sta MM+3
        ldx #6
.lg     stx GC
        jsr Legal
        bcc .nx
        ldx GC
        ldy MarkA,x
        lda MM,y
        ora MarkV,x
        sta MM,y
.nx     ldx GC
        dex
        bpl .lg
        rts
.menu2  lda HDIRT
        and #$20
        beq .mark
        lda MPH                 ; and those pictures, 20 bytes a unit: first the second half,
        eor #MENU_N/2
        sta MPH
        bne .keep
        lda HDIRT               ; then the first, and that is all
        and #$DF
        sta HDIRT
.keep   lda MPH
        clc
        adc #MENU_N/2-1
        tay
        lda #MENU_N/2
        sta HN
.ml     sty GC
        tya
        and #$03
        tax
        lda MenuV,y
        and MM,x
        ldx MenuX,y
        jsr BoardWr
        ldy GC
        dey
        dec HN
        bne .ml
        rts
.mark   lda HDIRT
        and #$10
        beq .price
        lda HDIRT               ; the bar under the chosen one
        and #$EF
        sta HDIRT
        ldy #3
.cl     sty TMP
        ldx MarkClr,y
        lda #0
        jsr BoardWr
        ldy TMP
        dey
        bpl .cl
        ldy ACT
        ldx MarkX,y
        lda MarkV,y
        jmp BoardWr
.price  lda HDIRT
        and #$08
        beq .num
        lda HDIRT
        and #$F7
        sta HDIRT
        jmp HudPrice
.num    lda HDIRT
        and #$04
        beq .col
        lda HDIRT               ; food and gold
        and #$FB
        sta HDIRT
        ldx WHO
        lda STF,x
        ldy #NSQ+1*HUD_N+HB_DIGIT+4
        jsr HudNum
        ldx WHO
        lda STG,x
        ldy #NSQ+4*HUD_N+HB_DIGIT+4
        jmp HudNum
.col    lda HDIRT
        lsr
        bcc .turn
        asl                     ; the colours, once the rest is there
        sta HDIRT
        ldx #NSQ+8*HUD_N+HB_LOW-1       ; both tables in one go: HudCR follows HudCL
.c1     lda HudCL-[NSQ+7*HUD_N],x
        ldy BWLAST
        bne .cw
        and #$0F                ; black and white: the colour's brightness only
.cw     jsr BoardWr
        dex
        cpx #NSQ+7*HUD_N
        bne .c1
        rts
.turn   lda #0                  ; the turns left, in the colour of whose turn it is
        sta HDIRT
        lda TURN
        sta TMP
        ldx #0
.tl     stx TMPX
        lda TMP
        cmp TurnCap,x
        bcc .k
        lda TurnCap,x
.k      sta TMP2                ; blocks lit in this byte
        lda TMP
        sec
        sbc TMP2
        sta TMP
        ldy TMP2
        lda TurnKind,x
        beq .pf0
        cmp #1
        beq .pf1
        lda BarLo,y
        jmp .w
.pf1    lda BarHi,y
        jmp .w
.pf0    lda BarLo,y
        asl
        asl
        asl
        asl
.w      pha
        lda TurnX,x
        tax
        pla
        jsr BoardWr
        ldx TMPX
        inx
        cpx #6
        bne .tl
        ldx WHO
        lda WhoCol,x
        ldy BWLAST
        bne .tw
        lda WhoBW,x
.tw     sta TMP
        ldx #NSQ+7*HUD_N+HB_TOP
        jsr BoardWr
        ldx #NSQ+8*HUD_N+HB_TOP
        jsr BoardWr
        lda #0                  ; the menu in the same colour: its lit lines, and
        ldy FLAST               ; its dark ones too if the picture is filled
        beq .gap
        lda TMP
.gap    sta TMP2
        lda #9
        sta TMPX
.mc     lda TMPX
        lsr
        lda TMP
        bcs .lit
        lda TMP2
.lit    sta GC
        lda TMPX
        clc
        adc #NSQ+7*HUD_N+HB_MENU
        tax
        lda GC
        jsr BoardWr
        txa
        adc #HUD_N
        tax
        lda GC
        jsr BoardWr
        dec TMPX
        bpl .mc
        rts

; HudNum: the number A, two digits, to the bands' byte at Y and the four
; below it. No tens digit under 10.
        SUBROUTINE
HudNum  sty TMPX
        ldx #$FF
        sec
.t      inx
        sbc #10
        bcs .t
        adc #10
        sta TMP                 ; the ones, times 5
        asl
        asl
        clc
        adc TMP
        sta TMP
        stx TMP2                ; the tens, times 5
        txa
        asl
        asl
        clc
        adc TMP2
        sta GC
        lda #5
        sta HN
.r      lda #0
        ldx TMP2
        beq .no
        ldx GC
        lda Digit,x
        asl
        asl
        asl
        asl
.no     ldx TMP
        ora Digit,x
        ldx TMPX
        jsr BoardWr
        dec TMPX
        inc TMP
        inc GC
        dec HN
        bne .r
        rts

; HudPrice: the price as blocks: a dash of three for each 5, a dot for each
; 1, a dark block between. Under food if it is paid in food, under gold if
; in gold. 16 blocks at most.
        SUBROUTINE
HudPrice
        ldx ACT
        jsr Price
        lda #0
        sta HP1
        sta HP2
        sta HN
        lda HPA
.dash   cmp #5
        bcc .dots
        sbc #5
        pha
        ldy #3
.dl     sec
        jsr .emit
        dey
        bne .dl
        clc
        jsr .emit
        pla
        jmp .dash
.dots   tax
        beq .pad
.d      sec
        jsr .emit
        clc
        jsr .emit
        dex
        bne .d
.pad    lda HN
        cmp #16
        bcs .wr
        clc
        jsr .emit
        jmp .pad
.wr     lda #0                  ; nothing under the other number
        ldy HPC
        ldx .off1,y
        jsr BoardWr
        inx                     ; the next table's byte is HUD_N on
        txa
        clc
        adc #HUD_N-1
        tax
        lda #0
        jsr BoardWr
        lda HP1
        ldy HPC
        ldx .on1,y
        jsr BoardWr
        txa
        clc
        adc #HUD_N
        tax
        lda HP2
        jmp BoardWr
.off1   .byte NSQ+4*HUD_N+HB_PRICE
.on1    .byte NSQ+1*HUD_N+HB_PRICE, NSQ+4*HUD_N+HB_PRICE
; The next block, lit if carry is set. PF1 shows its bit 7 first and PF2
; its bit 0, so the first eight roll in from the right and the rest from
; the left. Keeps X.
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
