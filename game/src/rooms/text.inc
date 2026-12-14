; The two lines of text under the board, drawn half a line at a time. Each
; half is 12 characters, made ready in TB and handed to the kit's DrawStr.
;
;   the top line      whose turn, food, gold and the turn's number.
;                     When the game is over: who won, and how
;   the bottom line   the cursor's square. In the menu: the choice and its
;                     price. When the game is over: each player's squares.
;                     As a game starts: who player 2 is
;
; tools/gen.py has the same words, and the test compares the two.

; TextUnit: draw one of the half lines asked for in TD.
        SUBROUTINE
TextUnit
        lda TD
        lsr
        bcc .t1
        lda TD
        and #$FE
        sta TD
        jsr TextTopL
        ldx #0
        lda #ST_ROW
        bne .out
.t1     lsr
        bcc .t2
        lda TD
        and #$FD
        sta TD
        jsr TextTopR
        ldx #12
        lda #ST_ROW
        bne .out
.t2     lsr
        bcc .t3
        lda TD
        and #$FB
        sta TD
        jsr TextBotL
        ldx #0
        lda #KN_ROW
        bne .out
.t3     lda TD
        and #$F7
        sta TD
        jsr TextBotR
        ldx #12
        lda #KN_ROW
.out    sta trow
        stx tcol
        lda #12
        sta tlen
        lda #TB
        sta tptr
        lda #0
        sta tptr+1
        jmp DrawStr

; TextCur: RSQ and X = the cursor's square.
TextCur lda CY
        asl
        asl
        asl
        ora CX
        sta RSQ
        tax
        rts

; TextWord: the 12 characters at Words+X into TB.
; TextMenu: the same from Menu+X.
        SUBROUTINE
TextWord
        ldy #0
.l      lda Words,x
        sta TB,y
        inx
        iny
        cpy #12
        bne .l
        rts

TextMenu
        ldy #0
.m      lda Menu,x
        sta TB,y
        inx
        iny
        cpy #12
        bne .m
        rts

; TextNum: A, 0 to 99, as two digits at TB+X.
        SUBROUTINE
TextNum ldy #"0"-1
        sec
.l      iny
        sbc #10
        bcs .l
        adc #10+"0"             ; the carry is clear here
        sty TB,x
        sta TB+1,x
        rts

; The top line's left half.
        SUBROUTINE
TextTopL
        lda MODE
        cmp #3
        beq .over
        ldx #W_STATL
        jsr TextWord
        lda PLAYER
        ora #"0"
        sta TB+1
        ldx PLAYER
        lda FOOD-1,x
        ldx #10
        jmp TextNum
.over   lda WINNER
        and #$03
        bne .won
        ldx #W_DRAW
        jmp TextWord
.won    ldx #W_WINS
        jsr TextWord
        lda WINNER
        and #$03
        ora #"0"
        sta TB+1
        rts

; And its right half.
        SUBROUTINE
TextTopR
        lda MODE
        cmp #3
        beq .over
        ldx #W_STATR
        jsr TextWord
        ldx PLAYER
        lda GOLD-1,x
        ldx #6
        jsr TextNum
        lda TURN
        ldx #10
        jmp TextNum
.over   ldx #W_BLANK
        lda WINNER
        and #$03
        beq .word               ; a draw needs no reason
        lda WINNER
        lsr
        lsr
        lsr
        lsr
        tay
        ldx TextHow-1,y
.word   jmp TextWord

TextHow .byte W_HOME, W_LAND, W_STORE

; The bottom line's left half.
        SUBROUTINE
TextBotL
        lda MODE
        cmp #3
        bne .play
        ldx #W_COUNT            ; each player's squares
        jsr TextWord
        lda TAX
        ldx #3
        jsr TextNum
        lda ATK
        ldx #10
        jmp TextNum
.play   cmp #1
        bne .square
        lda MSEL                ; the menu's choice: times 12
        asl
        adc MSEL
        asl
        asl
        tax
        jmp TextMenu
.square bit SET
        bpl .note
        lda SET                 ; who player 2 is: times 12
        and #$03
        sta R1
        asl
        adc R1
        asl
        asl
        adc #W_SET
        tax
        jmp TextWord
.note   ldx #V_NOTE             ; what the computer just did: times 12
        jsr BoardRd
        cmp #0
        beq .named
        and #$07
        sta R1
        asl
        adc R1
        asl
        asl
        adc #M_NOTE
        tax
        jmp TextMenu
.named  clc                     ; the square's name and its land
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
        jsr TextCur
        jsr BoardRd
        ldx #32                 ; NOT YET
        and #$40
        beq .land
        ldx RSQ
        jsr BoardRd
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
        rts

; And its right half.
        SUBROUTINE
TextBotR
        lda MODE
        cmp #3
        bne .play
        ldx #W_SQS
        jmp TextWord
.play   cmp #1
        bne .square
        ldx MSEL                ; the price of the menu's choice
        lda TextKind,x
        tax
        jsr TextMenu
        ldx MSEL
        beq .done               ; to explore is free
        cpx #6
        bcs .done               ; END TURN and BACK have no price
        lda ATK
        cpx #5
        beq .num
        lda TAX
        clc
        adc TextBase-1,x
.num    ldx #2
        jmp TextNum
.done   rts
.square bit SET
        bpl .note
        ldx #W_USE              ; and which land
        jsr TextWord
        lda SET
        and #$7C
        lsr
        lsr
        clc
        adc #1
        ldx #7
        jmp TextNum
.note   ldx #V_NOTE             ; where the computer did it, if player 1 can see there
        jsr BoardRd
        cmp #0
        beq .named
        sta R1
        and #$07
        beq .blank              ; it explored,
        cmp #6
        beq .blank              ; or let its turn go
        bit R1
        bvc .hid
        sec
        sbc #1                  ; times 8
        asl
        asl
        asl
        tax
        ldy #0
.n8     lda Note8,x
        sta TB,y
        inx
        iny
        cpy #8
        bne .n8
        clc                     ; the cursor is on the square
        lda CX
        adc #"A"
        sta TB+8
        clc
        lda CY
        adc #"1"
        sta TB+9
        lda #" "
        sta TB+10
        sta TB+11
        rts
.hid    ldx #W_SIGHT
        jmp TextWord
.blank  ldx #W_BLANK
        jmp TextWord
.named  jsr TextCur
        jsr BoardRd
        sta R1
        and #$40
        bne .seen
        ldx #W_SEEN             ; SEEN, to finish NOT YET
        jmp TextWord
.seen   lda R1
        and #$0C
        lsr
        lsr
        ldx RSQ
        cpx #HOME1
        beq .home
        cpx #HOME2
        bne .thing
.home   lda #4
.thing  sta R2                  ; times 5
        asl
        asl
        adc R2
        tax
        ldy #0
.l5     lda Thing5,x
        sta TB,y
        inx
        iny
        cpy #5
        bne .l5
        lda R1
        and #$30
        lsr
        lsr
        lsr
        lsr
        sta R2                  ; times 7
        asl
        asl
        asl
        sec
        sbc R2
        tax
        ldy #0
.l7     lda Owner7,x
        sta TB+5,y
        inx
        iny
        cpy #7
        bne .l7
        rts

; What each choice's price is counted in, and what it is before the realm's size is added.
TextKind .byte M_FREE, M_FOOD, M_GOLD, M_GOLD, M_GOLD, M_GOLD, M_NONE, M_NONE
TextBase .byte R_CLAIM_BASE, R_FARM_COST, R_FARM_COST, R_FARM_COST+1

W_STATL = 0
W_STATR = 12
W_WINS  = 24
W_DRAW  = 36
W_HOME  = 48
W_LAND  = 60
W_STORE = 72
W_BLANK = 84
W_COUNT = 96
W_SQS   = 108
W_SEEN  = 120
W_SET   = 132
W_USE   = 180
W_SIGHT = 192
Words   .byte "P1   FOOD 00"
        .byte " GOLD 00 T00"
        .byte "P1 WINS     "
        .byte "A DRAW      "
        .byte "HOME TAKEN  "
        .byte "MORE LAND   "
        .byte "MORE STORED "
        .byte "            "
        .byte "P1 00  P2 00"
        .byte "  SQUARES   "
        .byte "SEEN        "
        .byte "RIVAL SHREWD"
        .byte "RIVAL SHARP "
        .byte "TWO PLAYERS "
        .byte "RIVAL PLAIN "
        .byte "  LAND 00   "
        .byte "OUT OF SIGHT"

M_FOOD  = 96
M_GOLD  = 108
M_FREE  = 120
M_NONE  = 132
M_NOTE  = 144
Menu    .byte "> EXPLORE   "
        .byte "> CLAIM     "
        .byte "> FARM      "
        .byte "> MINE      "
        .byte "> FORT      "
        .byte "> ATTACK    "
        .byte "> END TURN  "
        .byte "> BACK      "
        .byte "  00 FOOD   "
        .byte "  00 GOLD   "
        .byte "  FREE      "
        .byte "            "
        .byte "P2 EXPLORED "           ; what the computer just did, by its choice
        .byte "P2 CLAIMED  "
        .byte "P2 BUILT    "
        .byte "P2 BUILT    "
        .byte "P2 BUILT    "
        .byte "P2 SEIZED   "
        .byte "P2 WAITED   "

Note8   .byte "LAND AT "               ; and where, for choices 1 to 5
        .byte "FARM AT "
        .byte "MINE AT "
        .byte "FORT AT "
        .byte "LAND AT "

Land8   .byte "PLAIN   "
        .byte "HILL    "
        .byte "WOOD    "
        .byte "WATER   "
        .byte "NOT YET "
Thing5  .byte "     "
        .byte "FARM "
        .byte "MINE "
        .byte "FORT "
        .byte "HOME "
Owner7  .byte "       "
        .byte "P1'S   "
        .byte "P2'S   "
