; Title: the game's name in big letters over a row of its own squares, and
; two choices under it.
;
;   > PLAYER 2    SHREWD RIVAL      the plain, shrewd or sharp rival, or a person
;     LAND        01                one of the cartridge's lands, by its number
;      PRESS FIRE TO PLAY
;
; Up and down choose the line, left and right change it, and SELECT steps
; player 2 on. Fire starts the game. The choices are in SET, which the board
; leaves alone, so RESET in the game comes back here with them as they were.
;
; This room borrows the board's variables: MSEL is the line, TD the pieces
; of text to draw, DP the next block of the picture, pA where that block is,
; and BLINK counts frames, to shake the computer's dice.

T_PIC_TICKS     = 26            ; a block of the picture: three bytes by ten rows
T_TEXT_TICKS    = TEXT_TICKS+6  ; half a line of text
T_BLOCKS        = 20            ; the picture is 4 blocks by 5: 96 dots by 50

        SUBROUTINE
TitleInit
        lda #0
        sta MSEL
        sta DP
        sta SND
        lda #$3F
        sta TD
        lda SET                 ; the board's notice is not for here
        and #$7F
        sta SET
        lda #<TitlePic
        sta pA
        lda #>TitlePic
        sta pA+1
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
TitleWork
        cmp #0
        beq .first
        jmp .units
.first  jsr Switches
        inc BLINK
        lda btnNew
        bpl .nofire
        lda RND                 ; fire: how long the title was up shakes the dice,
        eor BLINK
        sta RND
        lda #ROOM_BOARD         ; and the game begins
        sta nextroom
        rts
.nofire lda SET
        and #$7C
        sta TMP                 ; the land, kept while player 2 changes
        lda btnNew
        and #$02                ; SELECT: the next player 2
        bne .p2next
        lda joyNew
        and #$30                ; up or down: the other line
        beq .side
        lda MSEL
        eor #1
        sta MSEL
        lda TD
        ora #$05                ; both names again, for the mark
        sta TD
.side   lda joyNew
        and #$C0
        beq .units
        lda MSEL
        bne .land
        bit joyNew              ; player 2: right is the next, left the one before
        bmi .p2next
        dec SET
        jmp .p2set
.p2next inc SET
.p2set  lda SET
        and #$03
        ora TMP
        sta SET
        lda #$02
        bne .ask
.land   lda SET
        and #$03
        sta TMP
        lda SET
        bit joyNew              ; the land: right is the next number, round to the first
        bmi .lnext
        sec
        sbc #4
        jmp .lset
.lnext  clc
        adc #4
.lset   and #$7C
        ora TMP
        sta SET
        lda #$08
.ask    ora TD
        sta TD
.units  lda DP                  ; the picture first, a block a unit
        cmp #T_BLOCKS
        bcs .text
        TIME_LEFT T_PIC_TICKS
        bcc .out
        jsr TitleBlock
        jmp .units
.text   lda TD                  ; then the text, half a line a unit
        beq .out
        TIME_LEFT T_TEXT_TICKS
        bcc .out
        jsr TitleText
        jmp .text
.out    rts

; TitleBlock: block DP of the picture, three bytes across and ten rows down,
; from where pA points. Blocks go left to right, then down.
        SUBROUTINE
TitleBlock
        ldy #29
.copy   lda (pA),y
        sta pbuf,y
        dey
        bpl .copy
        clc
        lda pA
        adc #30
        sta pA
        bcc .put
        inc pA+1
.put    lda DP
        and #$03
        sta TMP
        asl
        adc TMP                 ; the block's first column: 0, 3, 6 or 9
        tax
        lda DP
        lsr
        lsr
        tay
        lda TitleTop,y
        tay
        inc DP
        jmp PutSquares

TitleTop .byte 79, 69, 59, 49, 39       ; each row of blocks' top, as the kernel counts
TitleRow .byte 56, 64, 72               ; the three lines of text
TitleBit .byte $01, $02, $04, $08, $10, $20

; TitleText: draw the lowest piece asked for in TD. Pieces 0 and 1 are the
; halves of player 2's line, 2 and 3 of the land's, 4 and 5 of the last line.
        SUBROUTINE
TitleText
        ldx #0
        lda TD
.find   lsr
        bcs .got
        inx
        bne .find
.got    lda TitleBit,x
        eor #$FF
        and TD
        sta TD
        lda #12
        sta tlen
        txa
        lsr                     ; the line, and carry: the right half
        tay
        lda #0
        bcc .col
        lda #12
.col    sta tcol
        lda TitleRow,y
        sta trow
        cpx #3
        beq .num
        cpx #1
        bne .name
        lda SET                 ; who player 2 is
        and #$03
        clc
        adc #6
        bne .str
.name   txa
        cpx #4
        bcs .str                ; the last line's halves are strings 4 and 5
        sta TMP                 ; a name, 0 or 2: and one more with the mark
        cpy MSEL
        bne .plain
        inc TMP
.plain  lda TMP
.str    sta TMP                 ; string A: times 12
        asl
        adc TMP
        asl
        asl
        clc
        adc #<TitleStr
        sta tptr
        lda #>TitleStr
        adc #0
        sta tptr+1
        jmp DrawStr
.num    lda #" "                ; the land's number
        ldy #11
.sp     sta TB,y
        dey
        bpl .sp
        lda SET
        and #$7C
        lsr
        lsr
        clc
        adc #1
        ldy #"0"-1
        sec
.tens   iny
        sbc #10
        bcs .tens
        adc #10+"0"             ; the carry is clear here
        sty TB
        sta TB+1
        lda #TB
        sta tptr
        lda #0
        sta tptr+1
        jmp DrawStr

TitleStr
        .byte "  PLAYER 2  "
        .byte "> PLAYER 2  "
        .byte "  LAND      "
        .byte "> LAND      "
        .byte "   PRESS FIR"
        .byte "E TO PLAY   "
        .byte "SHREWD RIVAL"           ; by SET's low two bits
        .byte "SHARP RIVAL "
        .byte "A PERSON    "
        .byte "PLAIN RIVAL "
