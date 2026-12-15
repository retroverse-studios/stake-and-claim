; Title: the game's name in big blocks; under it one of the game's pictures
; with its word, a new one every two seconds; and three choices.
;
;   1 PLAYER or 2 PLAYERS
;   PLAIN, SHREWD or SHARP: the rival, with one player
;   the land, by its name
;
; Up and down choose a line: it turns white. Left and right change it, with
; fire held or without. SELECT changes the players. Fire tapped starts the
; game. The choices are in SET, which the board leaves alone, so RESET in
; the game comes back here with them as they were.
;
; The screen is the board's: the same display routine reads the same
; cartridge RAM. The first choice is where the board's last row is, and the
; other two are in the bars. tools/screen.py is the model of every byte.
;
; This room borrows the board's variables: MSEL is the chosen line, DP
; counts the pieces of the name drawn, TP is where in its bytes that has got
; to, ACT is which picture and word shows, HDIRT says what to draw, and
; BLINK counts frames, for the pictures and to shake the computer's dice.
;   HDIRT: $80 clear the bars, $40 the picture and its word, $20 the land,
;   $10 the rival, $08 the players, $02 the first choice's colour,
;   $01 the bars' colours.

T_PIC           = 16            ; pieces of the name: 4 rows of 21 lines, 4 bytes across
T_STEPS         = 21            ; and then the colours of five rows
T_STEP_TICKS    = 24
T_HUD_TICKS     = 46

        SUBROUTINE
TitleInit
        lda #0
        sta DP
        sta SND
        sta AUDV0
        sta CPH
        sta MSEL
        sta ACT
        sta FH
        sta Q+1
        sta Q+2
        lda #1
        sta RPT
        sta BLINK
        lda #<TitlePic
        sta TP
        lda #>TitlePic
        sta TP+1
        lda #HB_LOW             ; the display routine may run before TitleSwitches does
        sta hudlow
        lda #$FF
        sta SWLAST
        lda SET                 ; the board's notice is not for here
        and #$7F
        sta SET
        and #$03                ; the rival, to come back to from two players
        cmp #$02
        beq .person
        sta RIVAL
.person lda #$FB                ; draw everything
        sta HDIRT
        jsr DlColClr            ; nothing shows until it is drawn
        lda #0
        sta pcnt
        ldx #2*HUD_N
        jmp HudClr

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
TitleWork
        cmp #0
        bne .units
        jsr TitleSwitches
        jsr TitleInput
.units  lda DP                  ; first the name, a piece a unit
        cmp #T_STEPS
        bcs .hud
        TIME_LEFT T_STEP_TICKS
        bcc .out
        jsr TitleStep
        jmp .units
.hud    lda HDIRT               ; then the rest, a part a unit
        beq .out
        TIME_LEFT T_HUD_TICKS
        bcc .out
        jsr TitleHud
        jmp .hud
.out    rts

; The switches, as the board's: left difficulty at A is the filled picture,
; TV type at black and white is greys.
        SUBROUTINE
TitleSwitches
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
        lda HDIRT               ; the choices' colours again,
        ora #$03
        sta HDIRT
        lda DP                  ; and the name's, if they have been begun
        cmp #T_PIC
        bcc .out
        lda #T_PIC
        sta DP
        lda #<TitleLine
        sta TP
        lda #>TitleLine
        sta TP+1
.out    rts

; The controls.
        SUBROUTINE
TitleInput
        inc BLINK
        lda BLINK               ; the next picture and its word
        and #T_ANIM-1
        bne .same
        ldx ACT
        inx
        cpx #N_ANIM
        bcc .item
        ldx #0
.item   stx ACT
        lda HDIRT
        ora #$40
        sta HDIRT
.same   lda SND                 ; a sound ends
        beq .quiet
        dec SND
        bne .quiet
        lda #0
        sta AUDV0
.quiet  lda btnNew
        and #$02                ; SELECT: the players
        beq .nosel
        jmp TitlePlayers
.nosel  bit btn
        bpl .up
        lda FH                  ; fire held
        bne .side
        inc FH
        bne .side
.up     lda FH                  ; fire let go with no push between: the game begins
        beq .line
        ldx #0
        stx FH
        cmp #1
        bne .line
        lda RND                 ; how long the title was up shakes the dice
        eor BLINK
        sta RND
        stx AUDV0
        lda #ROOM_BOARD
        sta nextroom
        rts
.line   lda joyNew              ; up and down, with fire up: the line above or below
        and #$30
        beq .side
        ldx MSEL
        and #$10
        beq .down
        dex
        bmi .side
        cpx #1
        bne .setl
        jsr TitleTwo            ; with two players there is no rival to choose
        bne .setl
        dex
        bpl .setl
.down   inx
        cpx #3
        bcs .side
        cpx #1
        bne .setl
        jsr TitleTwo
        bne .setl
        inx
.setl   stx MSEL
        lda #$03
        jmp TitleChanged
.side   lda joy                 ; left and right: change the line. On the land, held, it goes on
        and #$C0
        bne .push
        lda #1
        sta RPT
        rts
.push   lda joyNew
        and #$C0
        bne .first
        lda MSEL
        cmp #2
        bne .out
        dec RPT
        bne .out
        lda #6
        bne .move
.first  lda #20
.move   sta RPT
        lda FH                  ; a push with fire held: letting go will not start the game
        beq .dir
        lda #2
        sta FH
.dir    ldy #1                  ; Y = 1 for right, $FF for left
        bit joy
        bmi .go
        ldy #$FF
.go     ldx MSEL
        beq TitlePlayers
        dex
        beq TitleRival
        lda SET                 ; the land: the next or the one before, and round
        lsr
        lsr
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
        and #$03
        ora TMP
        sta SET
        lda #$20
        jmp TitleChanged
.out    rts

; TitleTwo: Z set if player 2 is a person. Keeps X and Y.
TitleTwo
        lda SET
        and #$03
        cmp #$02
        rts

; TitlePlayers: one player, against the rival last chosen, or two.
        SUBROUTINE
TitlePlayers
        jsr TitleTwo
        bne .two
        lda RIVAL
        bpl .who                ; (always)
.two    sta RIVAL
        lda MSEL                ; there is no rival to choose now
        cmp #1
        bne .keep
        dec MSEL
.keep   lda #2
.who    sta TMP
        lda SET
        and #$7C
        ora TMP
        sta SET
        lda #$1B
        bne TitleChanged

; TitleRival: the next rival or the one before, Y = 1 or $FF: plain, shrewd,
; sharp and round. In SET they are 3, 0 and 1.
        SUBROUTINE
TitleRival
        lda SET
        clc
        adc #1
        and #$03                ; 0 plain, 1 shrewd, 2 sharp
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
        sta RIVAL
        sta TMP
        lda SET
        and #$7C
        ora TMP
        sta SET
        lda #$10

; TitleChanged: draw the parts in A again, and tick.
TitleChanged
        ora HDIRT
        sta HDIRT
        lda #8
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        sta SND
        lda #6
        sta AUDV0
        rts

; TitleStep: the next piece of the name. Pieces 0 to T_PIC-1 are 21 lines
; of one of the four playfield bytes; the rest are a row's colours.
        SUBROUTINE
TitleStep
        lda DP
        cmp #T_PIC
        bcs .colour
        and #$03
        sta preg
        lda DP
        lsr
        lsr
        tax
        lda TRowTop,x
        sta prow
        lda #0
        sta pkeep
        ldy #20
.copy   lda (TP),y
        sta pbuf,y
        dey
        bpl .copy
        jsr PutSq
        jmp .on
.colour sbc #T_PIC              ; (carry is set)
        tax
        lda TRowTop,x
        clc
        adc #20
        sta TMP                 ; the row's last line
        jsr TitleBase
        ldy #20
.cl     lda (TP),y
        ora GC
        tax
        lda TCols,x
        sta pbuf,y
        dey
        bpl .cl
        ldy TMP
        jsr ColPut
.on     lda TP
        clc
        adc #21
        sta TP
        bcc .same
        inc TP+1
.same   inc DP
        rts

; TitleBase: GC = where the colours start in TCols: 8 for colour, 0 for
; black and white.
TitleBase
        lda SWLAST
        and #$08
        sta GC
        rts

; TitleHud: draw one of the parts asked for in HDIRT.
        SUBROUTINE
TitleHud
        lda HDIRT
        bpl .words
        and #$7F                ; clear the six playfield bytes of every band
        sta HDIRT
        lda #2*HUD_N
        sta pcnt
        ldx #8*HUD_N
        jmp HudClr
.words  and #$78
        beq .first
        FARW WordsUnit
        rts
.first  lda HDIRT
        and #$02
        beq .col
        lda HDIRT               ; the first choice's lines: white if it is the chosen one
        and #$FD
        sta HDIRT
        jsr TitleBase
        lda #0
        jsr TitleShade
        ldx #20
.fl     sta pbuf,x
        dex
        bpl .fl
        ldy #BLINES-1
        jmp ColPut
.col    ldx CPH                 ; the bars' colours, 16 bytes a unit, from the end of the two tables
        bne .go
        ldx #2*HUD_N
.go     txa
        sec
        sbc #16
        bcs .more
        lda #0
.more   sta HT                  ; where this unit stops
        sta CPH
        bne .c0
        lda HDIRT               ; the last unit
        and #$FE
        sta HDIRT
.c0     jsr TitleBase
.c1     dex
        ldy #0                  ; the two tables are the same: each half of a band has its colour
        cpx #HUD_N
        bcc .left
        ldy #HUD_N
.left   sty HT2
        txa
        sec
        sbc HT2
        tay
        lda THudC,y
        lsr                     ; bit 0: a band that is dark unless the picture is filled
        bcc .lit
        tay
        lda SWLAST
        and #$40
        beq .put                ; A is 0: dark
        tya
.lit    tay
        beq .put                ; dark
        jsr TitleShade
.put    jsr HudWr
        cpx HT
        bne .c1
        rts

; TitleShade: A = the colour of choice A's line: white if it is the chosen
; one, dim if not. GC is TitleBase's. Keeps X.
        SUBROUTINE
TitleShade
        ldy #T_DIM
        cmp MSEL
        bne .dim
        ldy #T_WHITE
.dim    tya
        ora GC
        tay
        lda TCols,y
        rts
