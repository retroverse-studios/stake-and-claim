; Title: two pages on the board's screen.
;
;   The title: the game's name in big blocks, START, SETTINGS, and at the
;   bottom one of the game's pictures with its word, a new one every two
;   seconds. Up and down choose START or SETTINGS, and fire does it.
;   SELECT opens the settings too.
;
;   The settings: one person or two; the rival's level, EASY, NORMAL or
;   HARD, with one; FOG ON or OFF; SOUND ON or OFF; and the land, by its
;   name. Up and down choose a line. Left and right change it, with fire
;   held or without. Fire tapped, or SELECT, goes back to the title.
;
; The chosen line is white and the others dim.
;
; The choices: SET's bits 0-1 are who player 2 is (0 the normal rival, 1
; the hard one, 2 a person, 3 the easy one), bits 2-6 the land, and bit 7 is
; set for no fog. RIVAL's bits 0-1 are the rival last chosen, kept while
; player 2 is a person, and its bit 7 is set for no sound. The board leaves
; both alone, so RESET in the game comes back with them as they were.
;
; The screen is the board's: the same display routine reads the same
; cartridge RAM. Where the board is there are six rows of 21 lines; a row
; holds the name's blocks or one line of small letters. The bars hold two
; more lines of small letters. tools/screen.py is the model of every byte.
;
; This room borrows the board's variables:
;   Q+3    the page: 0 the title, 1 the settings
;   MSEL   the chosen line
;   HDIRT  lines to draw: bits 0-5 the rows, 6 and 7 the bars' two lines
;   Q+1    which of a row's four playfield bytes is drawn next
;   CROW   colours to set: bits 0-5 the rows, bit 6 the bars
;   Q+0    1: clear the bars first
;   ACT    which picture and word shows
;   BLINK  counts frames, for the pictures and to shake the computer's dice

T_PIECE_TICKS   = 24            ; one playfield byte of a row
T_BAR_TICKS     = 46            ; a line of the bars, or clearing them
T_COL_TICKS     = 20            ; a row's colours, or a part of the bars'

        SUBROUTINE
TitleInit
        lda #0
        sta SND
        sta AUDV0
        sta MSEL
        sta ACT
        sta FH
        sta Q+3
        lda #1
        sta RPT
        sta BLINK
        lda #HB_LOW             ; the display routine may run before TitleSwitches does
        sta hudlow
        lda SWCHB
        and #$48
        sta SWLAST
        lda SET                 ; the rival, to come back to from two players
        and #$03
        cmp #$02
        beq TitleFresh
        sta TMP
        lda RIVAL
        and #$80
        ora TMP
        sta RIVAL

; TitleFresh: draw the whole page again, from dark.
TitleFresh
        lda #0
        sta Q+1
        sta CPH
        lda #1
        sta Q+0
        lda #$FF
        sta HDIRT
        lda #$7F
        sta CROW
        jsr DlColClr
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
.units  lda Q+0                 ; first clear the bars' six playfield bytes of every band,
        beq .draw
        TIME_LEFT T_BAR_TICKS
        bcc .out
        lda #0
        sta Q+0
        lda #2*HUD_N
        sta pcnt
        ldx #8*HUD_N
        jsr HudClr
.draw   lda HDIRT               ; then the lines, a part a unit,
        beq .col
        and #$3F
        bne .piece
        TIME_LEFT T_BAR_TICKS
        bcs .dgo
.out    rts
.piece  TIME_LEFT T_PIECE_TICKS
        bcc .out
.dgo    jsr TitleDraw
        jmp .draw
.col    lda CROW                ; and then their colours
        beq .out
        TIME_LEFT T_COL_TICKS
        bcc .out
        jsr TitleColour
        jmp .col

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
        jsr TitleShades         ; every colour again
.out    rts

; The controls.
        SUBROUTINE
TitleInput
        inc BLINK
        lda Q+3                 ; on the title, the next picture and its word
        bne .same
        lda BLINK
        and #T_ANIM-1
        bne .same
        ldx ACT
        inx
        cpx #N_ANIM
        bcc .item
        ldx #0
.item   stx ACT
        lda HDIRT
        ora #$80
        sta HDIRT
.same   lda SND                 ; a sound ends
        beq .quiet
        dec SND
        bne .quiet
        lda #0
        sta AUDV0
.quiet  lda btnNew
        and #$02                ; SELECT: the other page
        bne .page
        bit btn
        bpl .up
        lda FH                  ; fire held
        bne .side
        inc FH
        bne .side
.up     lda FH                  ; fire let go with no push between
        beq .line
        ldx #0
        stx FH
        cmp #1
        bne .line
        lda Q+3
        bne .page               ; on the settings: back to the title
        lda MSEL
        bne .page               ; on SETTINGS: the settings
        lda RND                 ; on START: how long the title was up shakes the dice,
        eor BLINK
        sta RND
        stx AUDV0
        lda #ROOM_BOARD         ; and the game begins
        sta nextroom
        rts
.page   lda Q+3
        eor #1
        sta Q+3
        lda #0
        sta MSEL
        sta FH
        jsr TitleTick
        jmp TitleFresh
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
        jsr TitleNoRival        ; with two players there is no rival to choose
        bne .setl
        dex
        bpl .setl
.down   inx
        ldy Q+3
        txa
        cmp TitleLines,y
        bcs .side
        cpx #1
        bne .setl
        jsr TitleNoRival
        bne .setl
        inx
.setl   stx MSEL
        jsr TitleShades
        jmp TitleTick
.side   lda Q+3                 ; left and right, on the settings: change the line. On the
        beq .out                ; land, held, it goes on
        lda joy
        and #$C0
        bne .push
        lda #1
        sta RPT
.out    rts
.push   lda joyNew
        and #$C0
        bne .first
        lda MSEL
        cmp #4
        bne .out
        dec RPT
        bne .out
        lda #6
        bne .move
.first  lda #20
.move   sta RPT
        lda FH                  ; a push with fire held: letting go will not leave the page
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
        lda #$80
        bne TitleChanged
.fog    lda SET
        eor #$80
        sta SET
        lda #$20
        bne TitleChanged
.sound  lda RIVAL
        eor #$80
        sta RIVAL
        lda #$40
        bne TitleChanged

; How many lines each page has to choose from.
TitleLines .byte 2, 5

; TitleNoRival: Z set if there is no rival's line to choose: on the settings
; with two players. Keeps X.
        SUBROUTINE
TitleNoRival
        lda Q+3
        beq .is                 ; the title's second line is SETTINGS
        lda SET
        and #$03
        cmp #$02
        rts
.is     lda #1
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
        lda #$18                ; the people, and the rival's line
        bne TitleChanged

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
        lda #$10

; TitleChanged: draw the lines in A again, and tick. A row that was half
; drawn is begun again.
TitleChanged
        ora HDIRT
        sta HDIRT
        lda #0
        sta Q+1

; TitleTick: the sound of a change, if the sound is on.
TitleTick
        bit RIVAL
        bmi .mute
        lda #8
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        sta SND
        lda #6
        sta AUDV0
.mute   rts

; TitleShades: set every colour again, from the first.
TitleShades
        lda #$7F
        sta CROW
        lda #0
        sta CPH
        rts

BitOf   .byte $01, $02, $04, $08, $10, $20, $40, $80

; TitleLow: X = the lowest bit set in A, which is not 0.
        SUBROUTINE
TitleLow
        ldx #$FF
.l      inx
        lsr
        bcc .l
        rts

; TitleDraw: draw the first line asked for in HDIRT: a line of the bars, or
; one playfield byte of a row.
        SUBROUTINE
TitleDraw
        lda HDIRT
        jsr TitleLow
        stx HT2
        cpx #4
        bcs .words
        lda Q+3
        bne .words
        txa                     ; a row of the name: 21 bytes for this playfield byte
        asl
        asl
        ora Q+1
        tay
        lda PicLo,y
        sta TP
        lda PicHi,y
        sta TP+1
        lda Q+1
        sta preg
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
        jmp .step
.words
        FARW WordsRow
        lda HDIRT
        and #$3F
        beq .done               ; a line of the bars is drawn in one go
.step   inc Q+1
        lda Q+1
        cmp #4
        bcc .out
        lda #0
        sta Q+1
.done   lda HDIRT
        jsr TitleLow
        lda BitOf,x
        eor HDIRT
        sta HDIRT
.out    rts

; TitleBase: GC = where the colours start in TCols: 8 for colour, 0 for
; black and white.
TitleBase
        lda SWLAST
        and #$08
        sta GC
        rts

; TitleColour: set the first colours asked for in CROW: a row's 21 lines,
; or 16 bytes of the bars' two tables.
        SUBROUTINE
TitleColour
        jsr TitleBase
        lda CROW
        jsr TitleLow
        cpx #6
        beq .bars
        stx TMP
        cpx #4
        bcs .one
        lda Q+3
        bne .one
        lda Mul21,x             ; a row of the name: each line has its colour
        clc
        adc #20
        tax
        ldy #20
.cl     stx TMPX
        lda TitleLine,x
        ora GC
        tax
        lda TCols,x
        sta pbuf,y
        ldx TMPX
        dex
        dey
        bpl .cl
        bmi .put
.one    jsr TitleRowCol         ; a row of small letters is all one colour
        ldy #20
.fl     sta pbuf,y
        dey
        bpl .fl
.put    ldx TMP
        ldy TRowEnd,x
        jsr ColPut
        ldx TMP
.clear  lda BitOf,x
        eor CROW
        sta CROW
        rts
.bars   ldx CPH                 ; from the end of the two tables
        bne .go
        ldx #2*HUD_N
.go     txa
        sec
        sbc #16
        bcs .more
        lda #0
.more   sta HT                  ; where this unit stops
        sta CPH
.c1     dex
        ldy #0                  ; the two tables are the same: each half of a band has its colour
        cpx #HUD_N
        bcc .left
        ldy #HUD_N
.left   sty HT3
        txa
        sec
        sbc HT3
        tay
        lda THudC,y
        lsr                     ; bit 0: a band that is dark unless the picture is filled
        bcc .lit
        tay
        lda SWLAST
        and #$40
        beq .w                  ; A is 0: dark
        tya
.lit    tay
        beq .w                  ; dark
        jsr TitleBarCol
.w      jsr HudWr
        cpx HT
        bne .c1
        txa
        bne .out
        ldx #6                  ; the last unit
        bne .clear
.out    rts

; TitleRowCol: A = the colour of row TMP's small letters.
        SUBROUTINE
TitleRowCol
        lda TMP
        ldy Q+3
        bne .set
        sec                     ; the title: START and SETTINGS are lines 0 and 1
        sbc #4
        bpl TitleShade
.set    cmp #0
        beq TitleGold           ; the settings: the heading,
        sec
        sbc #3
        bpl TitleShade          ; and lines 0 to 2
        lda #0                  ; rows with nothing in them
        rts

; TitleBarCol: A = the colour of the bars' line A, 1 or 2. Keeps X.
TitleBarCol
        ldy Q+3
        bne .lines
        cmp #2                  ; the title: nothing, and the picture and its word
        beq TitleGold
        lda #0
        rts
.lines  clc                     ; the settings: lines 3 and 4
        adc #2

; TitleShade: A = the colour of line A: white if it is the chosen one, dim
; if not. GC is TitleBase's. Keeps X.
TitleShade
        ldy #T_DIM
        cmp MSEL
        bne TitleCol
        ldy #T_WHITE
TitleCol
        tya
        ora GC
        tay
        lda TCols,y
        rts
TitleGold
        ldy #T_GOLD
        bne TitleCol
