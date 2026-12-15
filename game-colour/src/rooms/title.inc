; Title: the game's name in big blocks, a row of its own squares, and in
; the bars under them the two choices a game starts with.
;
;   Where food is in the game: the number of the land, 1 to NLANDS.
;   Where the menu is: who player 2 is. A sword and 1, 2 or 3, for the
;   plain, shrewd or sharp rival, or two people. A bar marks the choice.
;
; Left and right, or SELECT, change player 2. Up and down change the land.
; Fire starts the game. The choices are in SET, which the board leaves
; alone, so RESET in the game comes back here with them as they were.
;
; The screen is the board's: the same display routine reads the same
; cartridge RAM. tools/screen.py holds the picture and is the model of
; every byte.
;
; This room borrows the board's variables: DP counts the pieces of the
; picture drawn, TP is where in the picture's bytes it has got to, HDIRT
; says which of the bars to draw, and BLINK counts frames, to shake the
; computer's dice.
;   HDIRT: $80 clear, $20 the choices' pictures, $10 the marker,
;   $04 the land's number, $01 the colours.

T_PIC           = 24            ; pieces of the picture: 6 rows of 21 lines, 4 bytes across
T_STEPS         = 30            ; and then each row's colours
T_STEP_TICKS    = 24
T_HUD_TICKS     = 40

        SUBROUTINE
TitleInit
        lda #0
        sta DP
        sta SND
        sta AUDV0
        sta MPH
        sta CPH
        lda #1
        sta RPT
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
        lda #$B5                ; all of the bars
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
.units  lda DP                  ; first the picture, a piece a unit
        cmp #T_STEPS
        bcs .hud
        TIME_LEFT T_STEP_TICKS
        bcc .out
        jsr TitleStep
        jmp .units
.hud    lda HDIRT               ; then the bars, a part a unit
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
        lda HDIRT               ; the bars' colours again,
        ora #$01
        sta HDIRT
        lda DP                  ; and the picture's, if they have been begun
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
        lda SND                 ; a sound ends
        beq .quiet
        dec SND
        bne .quiet
        lda #0
        sta AUDV0
.quiet  lda btnNew
        bpl .nofire
        lda RND                 ; fire: how long the title was up shakes the dice,
        eor BLINK
        sta RND
        lda #0
        sta AUDV0
        lda #ROOM_BOARD         ; and the game begins
        sta nextroom
        rts
.nofire lda btnNew
        and #$02                ; SELECT: the next player 2
        bne .next
        lda joyNew
        bmi .next               ; right: the same
        asl
        bpl .land
        lda #3                  ; left: the one before
        bne .who
.next   lda #1
.who    clc
        adc SET
        and #$03
        sta TMP
        lda SET
        and #$7C
        ora TMP
        sta SET
        lda #$10
        bne .changed
.land   lda joy                 ; up and down: the land. Held, it goes on
        and #$30
        bne .push
        lda #1
        sta RPT
        rts
.push   lda joyNew
        and #$30
        bne .first
        dec RPT
        bne .out
        lda #6
        bne .move
.first  lda #20
.move   sta RPT
        lda SET
        lsr
        lsr
        tax                     ; the land, 0 to NLANDS-1
        lda joy
        and #$10
        beq .down
        inx                     ; up: the next, and round to the first
        cpx #NLANDS
        bcc .set
        ldx #0
        beq .set
.down   dex                     ; down: the one before, and round to the last
        bpl .set
        ldx #NLANDS-1
.set    txa
        asl
        asl
        sta TMP
        lda SET
        and #$03
        ora TMP
        sta SET
        lda #$04
.changed
        ora HDIRT
        sta HDIRT
        lda #8                  ; a tick
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        sta SND
        lda #6
        sta AUDV0
.out    rts

; TitleStep: the next piece of the picture. Pieces 0 to T_PIC-1 are 21
; lines of one of the four playfield bytes; the rest are a row's colours.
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
        lda SWLAST              ; 8 for colour, 0 for black and white
        and #$08
        sta GC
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

; TitleHud: draw one of the parts of the bars asked for in HDIRT.
        SUBROUTINE
TitleHud
        lda HDIRT
        bpl .menu
        and #$7F                ; clear the six playfield bytes of every band
        sta HDIRT
        lda #2*HUD_N
        sta pcnt
        ldx #8*HUD_N
        jmp HudClr
.menu   and #$20
        beq .mark
        lda MPH                 ; the choices' pictures, ten bytes a unit: first the
        eor #10                 ; second half,
        sta MPH
        bne .keep
        lda HDIRT               ; then the first, and that is all
        and #$DF
        sta HDIRT
.keep   ldy MPH                 ; TMenu is in the bars' order: a table's five rows, then the next table's
        ldx #O_B+HB_MENU
        tya
        beq .first
        ldx #O_D+HB_MENU
.first  lda #2
        sta HN
.mo     lda #5
        sta HT3
.ml     sty HT
        lda TMenu,y
        jsr HudWr               ; a row is two bands: the dark line, and the lit one
        inx
        jsr HudWr
        ldy HT
        inx
        iny
        dec HT3
        bne .ml
        txa
        clc
        adc #HUD_N-10
        tax
        dec HN
        bne .mo
        rts
.mark   lda HDIRT
        and #$10
        beq .num
        lda HDIRT               ; the bar under the choice
        and #$EF
        sta HDIRT
        lda #0
        ldx #O_B+HB_MARK
        jsr HudWr
        ldx #O_C+HB_MARK
        jsr HudWr
        ldx #O_E+HB_MARK
        jsr HudWr
        lda SET
        and #$03
        tay
        ldx TMarkX,y
        lda TMarkV,y
        jmp HudWr
.num    lda HDIRT
        and #$04
        beq .col
        lda HDIRT               ; the land's number, from 1
        and #$FB
        sta HDIRT
        lda SET
        lsr
        lsr
        clc
        adc #1
        ldy #O_B+HB_DIGIT+9
        jmp TitleNum
.col    ldx CPH                 ; the colours, 16 bytes a unit, from the end of the two tables
        bne .go
        ldx #2*HUD_N
.go     txa
        sec
        sbc #16
        bcs .more
        lda #0
.more   sta HT                  ; where this unit stops
        sta CPH
        bne .c1
        lda HDIRT               ; the last unit
        and #$FE
        sta HDIRT
.c1     dex
        lda THudC,x
        jsr TitleCol
        jsr HudWr
        cpx HT
        bne .c1
        rts

; TitleCol: the colour a band has now, from its code in THudC. Bit 0 marks
; a band that is dark unless the picture is filled. Keeps X.
        SUBROUTINE
TitleCol
        lsr
        bcc .lit
        tay
        lda SWLAST
        and #$40
        bne .fill
        rts                     ; A is 0
.fill   tya
.lit    tay
        beq .ret                ; dark
        lda SWLAST
        and #$08
        bne .c
        iny
        iny
        iny
.c      lda TBar-1,y
.ret    rts

; TitleNum: the number A, two digits, to the bands' byte at Y and the nine
; below it, two a row. No tens digit under 10.
        SUBROUTINE
TitleNum
        sty HX
        ldx #$FF
        sec
.t      inx
        sbc #10
        bcs .t
        adc #10
        sta HT                  ; the ones, times 5
        asl
        asl
        clc
        adc HT
        sta HT
        stx HT2                 ; the tens, times 5
        txa
        asl
        asl
        clc
        adc HT2
        sta HT3
        lda #5
        sta HN
.r      lda #0
        ldx HT2
        beq .no
        ldx HT3
        lda TDigit,x
        asl
        asl
        asl
        asl
.no     ldx HT
        ora TDigit,x
        ldx HX
        jsr HudWr
        dex                     ; and the line under it, lit if the picture is filled
        jsr HudWr
        dec HX
        dec HX
        inc HT
        inc HT3
        dec HN
        bne .r
        rts
