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
; The screen has a display routine of its own, TitleKernel in the fixed
; slice: four rows of 21 lines in playfield blocks, for the name or the
; settings' heading, and under them five lines of small letters, drawn with
; the two players. tools/screen.py is the model of every byte.
;
; This room borrows the board's variables:
;   Q+3    the page: 0 the title, 1 the settings, 2 the report card (card.inc)
;   MSEL   the chosen line
;   DP     pieces of the blocks drawn so far: 16 is all
;   HDIRT  lines of small letters to write: bits 0-4; bit 5 the picture
;   Q+1    pieces of the picture drawn so far: 4 is all
;   CROW   colours to set: bits 0-3 the rows of blocks, bit 4 the letters, bit 5 the picture
;   ACT    which picture and word shows
;   BLINK  counts frames, for the pictures and to shake the computer's dice

T_PIECE_TICKS   = 24            ; one playfield byte of a row of blocks
T_SLOT_TICKS    = 34            ; a line of small letters
T_COL_TICKS     = 28            ; a row's colours, or the letters'
T_PIECES        = 16

        SUBROUTINE
TitleInit
        lda #0
        sta SND
        sta AUDV0
        sta MSEL
        sta ACT
        sta FH
        sta Q+3
        lda WINNER              ; from a game that is over: its report card. Fire is
        bpl .title              ; still down, and letting it go does not leave the page
        and #$7F
        sta WINNER
        lda #2
        sta Q+3
        sta FH
.title  lda #1
        sta RPT
        sta BLINK
        lda SWCHB
        and #$08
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
        sta DP
        sta Q+1
        lda #$3F
        sta HDIRT
        sta CROW
        jsr DlColClr
        ldx #O_TXTCOL+SLOTS     ; and the letters' colours
        lda #O_TXTCOL
        sta pcnt
        jmp HudClr

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
TitleWork
        cmp #0
        bne .units
        jsr TitleSwitches
        jsr TitleInput
.units  lda DP                  ; first the blocks, a piece a unit,
        cmp #T_PIECES
        bcs .draw
        TIME_LEFT T_PIECE_TICKS
        bcc .out
        jsr TitlePiece
        jmp .units
.draw   lda HDIRT               ; then the small letters, a line a unit,
        beq .col
        TIME_LEFT T_SLOT_TICKS
        bcc .out
        lda HDIRT
        jsr TitleLow
        cpx #5
        beq .pic
        stx HT2
        lda BitOf,x
        eor HDIRT
        sta HDIRT
        ldy #SL_WORDS
        lda Q+3
        cmp #2
        bne .words
        ldy #SL_CARD            ; the card's lines are at the same address in their slice
.words
        FARW WordsSlot
        jmp .draw
.pic    jsr TitlePic            ; and the picture, a playfield byte a unit
        jmp .draw
.col    lda CROW                ; and then the colours
        beq .out
        TIME_LEFT T_COL_TICKS
        bcc .out
        jsr TitleColour
        jmp .col
.out    rts

; The TV type switch: at black and white, greys. (The left difficulty
; switch does nothing here: the small letters are not striped.)
        SUBROUTINE
TitleSwitches
        lda #0
        sta COLUBK
        lda SWCHB
        and #$08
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
        lda #0
        sta Q+1
        lda HDIRT
        ora #$30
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
.page   ldx #0                  ; the title, from the settings or the card
        lda Q+3
        bne .to
        inx
.to     stx Q+3
        lda #0
        sta MSEL
        sta FH
.fresh  jsr TitleTick
        jmp TitleFresh
.line   lda Q+3
        cmp #2
        beq .card
        lda joyNew              ; up and down, with fire up: the line above or below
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
        lsr                     ; land, held, it goes on
        bcc .out
        lda joy
        and #$C0
        bne .push
        lda #1
        sta RPT
.out    rts
.card   lda joyNew              ; on the card, a push of the stick: its next half, then
        beq .out                ; the other realm's
        inc MSEL
        lda MSEL
        and #$03
        sta MSEL
        jmp .fresh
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
        lda #$10
        bne TitleChanged
.fog    lda SET
        eor #$80
        sta SET
        lda #$04
        bne TitleChanged
.sound  lda RIVAL
        eor #$80
        sta RIVAL
        lda #$08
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
        lda #$03                ; the people, and the rival's line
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
        lda #$02

; TitleChanged: write the lines in A again, and tick.
TitleChanged
        ora HDIRT
        sta HDIRT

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
        lda #$3F
        sta CROW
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

; TitlePiece: the next piece of the page's blocks: 21 lines of one of the
; four playfield bytes of a row.
        SUBROUTINE
TitlePiece
        lda Q+3                 ; the settings' pieces come after the title's
        and #$01                ; (the card has the title's)
        asl
        asl
        asl
        asl
        ora DP
        tay
        lda PicLo,y
        sta TP
        lda PicHi,y
        sta TP+1
        lda DP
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
        inc DP
        jmp PutSq

; TitlePic: the next of the four playfield bytes of the picture that shows
; on the title with its word: one of the game's, in the game's blocks, in the
; middle of the screen. Each of its five rows is two lines. Only the two
; middle bytes have any of it.
        SUBROUTINE
TitlePic
        ldx Q+1
        stx preg
        lda #NAME_LINES
        sta prow
        lda #0
        sta pkeep
        ldy #20
.z      sta pbuf,y
        dey
        bpl .z
        dex
        cpx #2
        bcs .put
        lda ACT                 ; ten bytes a picture: five for each
        asl
        sta TMP
        asl
        asl
        adc TMP
        cpx #1
        bcc .i
        adc #4
.i      tax
        ldy #PIC_TOP
.r      lda TickPic,x
        sta pbuf,y
        sta pbuf+1,y
        inx
        iny
        iny
        cpy #PIC_TOP+10
        bne .r
.put    inc Q+1
        lda Q+1
        cmp #4
        bcc .go
        lda HDIRT
        and #$DF
        sta HDIRT
.go     jmp PutSq

; TitleBase: GC = where the colours start in TCols: 8 for colour, 0 for
; black and white.
TitleBase
        lda SWLAST
        sta GC
        rts

; TitleColour: set the first colours asked for in CROW: a row of blocks'
; 21 lines, or the five lines of letters'.
        SUBROUTINE
TitleColour
        jsr TitleBase
        lda CROW
        jsr TitleLow
        lda BitOf,x
        eor CROW
        sta CROW
        cpx #4
        beq .slots
        bcc .rows
        jsr TitleGold           ; the picture's lines
        ldy #20
.g      sta pbuf,y
        dey
        bpl .g
        ldy #NAME_LINES+20
        jmp ColPut
.rows   stx TMP
        lda Q+3                 ; the settings' lines come after the title's four rows
        and #$01
        asl
        asl
        ora TMP
        tax
        lda Mul21,x             ; the row's last line
        tax
        ldy #20
.cl     stx TMPX
        lda TitleLine,x
        sta pbuf+22
        and #$07
        ora GC
        tax
        lda TCols,x
        ldx GC                  ; in colour, a line of the name has a brightness of its own
        beq .flat
        ldx pbuf+22
        cpx #$10
        bcc .flat
        and #$F0
        sta pbuf+22+1
        txa
        lsr
        lsr
        lsr
        lsr
        ora pbuf+22+1
.flat   sta pbuf,y
        ldx TMPX
        dex
        dey
        bpl .cl
        ldx TMP
        ldy TRowEnd,x
        jmp ColPut
.slots  ldx #SLOTS-1
.sl     stx TMP
        jsr TitleSlotCol
        pha
        lda TMP
        clc
        adc #O_TXTCOL
        tax
        pla
        jsr HudWr
        ldx TMP
        dex
        bpl .sl
        rts

; TitleSlotCol: A = the colour of line TMP of the small letters.
        SUBROUTINE
TitleSlotCol
        lda TMP
        ldy Q+3
        cpy #2
        beq .card
        cpy #1
        beq TitleShade          ; the settings: its five lines
        cmp #4                  ; the title: the picture and its word,
        beq TitleGold
        sec                     ; and START and SETTINGS are lines 0 and 1
        sbc #1
        cmp #2
        bcc TitleShade
        lda #0
        rts
.card   tay                     ; the card: the realm's colour, white, and the last line gold
        beq .who
        cmp #4
        beq TitleGold
        ldy #T_WHITE
        bne TitleCol
.who    lda MSEL
        lsr
        tay
        bpl TitleCol

; TitleShade: A = the colour of line A: white if it is the chosen one, dim
; if not. GC is TitleBase's.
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
