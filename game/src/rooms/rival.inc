; The computer's player. It is always player 2. It does not look ahead: it
; gives every move open to it a score, and makes the one that scores most.
; It knows what its own realm has seen and both stores, which are on the
; screen, and nothing else.
;
; tools/rival.py is the same player in Python, sum for sum, and the test
; holds this one to it. Scores are whole numbers up to 255.
;
; It thinks a little each time it is called: three times to get ready, once for
; each square, and once to make its move. SCAN says where it is.

; RivalStep: think a little more. When the move is made, MODE is no longer 6.
        SUBROUTINE
RivalStep
        jsr RulesBits
        jsr RulesLevel
        sta LV
        lda SCAN
        cmp #$FF
        bne .ready2
        lda EB                  ; getting ready, 1: what player 1 pays on top
        jsr Tally
        ldx TCNT
        lda Div3,x
        ldx #V_ETAX
        jsr BoardWr
        dec SCAN
        rts
.ready2 cmp #$FE
        bne .ready3
        lda PB                  ; 2: what the rival pays on top,
        jsr Tally
        ldx TCNT
        lda Div3,x
        sta TAX
        lda TGOLD               ; its gold a turn less its food a turn, held to 9 either way,
        sec
        sbc TFOOD
        bmi .neg
        cmp #10
        bcc .diff
        lda #9
        bne .diff
.neg    cmp #$F7
        bcs .diff
        lda #$F7
.diff   ldx #V_DIFF
        jsr BoardWr
        lda LV                  ; and whether it is saving for player 1's home: only the sharp
        cmp #3                  ; rival, beside that home, without the gold to take it yet
        bne .nosave
        lda #HOME1
        sta RSQ
        jsr RulesLegal
        jsr RulesShield         ; a fort beside the home must fall first: nothing to save for yet
        bcs .nosave
        lda PB
        jsr RulesTouch
        bcc .nosave
        ldx PLAYER
        lda GOLD-1,x
        cmp ATK
        bcs .nosave
        lda #1
        bne .save
.nosave lda #0
.save   ldx #V_SAVE
        jsr BoardWr
        lda #6                  ; the best so far: end the turn, which scores 0
        ldx #V_BACT
        jsr BoardWr
        lda #0
        sta BSC
        lda #$FD
        sta SCAN
        rts

.ready3 cmp #$FD
        bne .square
        lda LV                  ; 3: whether to guard its home. Only the sharp rival, with no
        cmp #3                  ; fort beside its home yet, once it sees a square of player 1's
        bne .nogrd              ; within three steps of it
        ldx #HOME2-1
        jsr BoardRd
        and #$3C
        cmp #$2C
        beq .nogrd
        ldx #HOME2+8
        jsr BoardRd
        and #$3C
        cmp #$2C
        beq .nogrd
        lda #8
        sta TMP
.near   ldx TMP
        lda RivalNear,x
        tax
        jsr BoardRd
        and #$B0
        cmp #$90
        beq .grd
        dec TMP
        bpl .near
.nogrd  lda #0
        beq .gset
.grd    lda #1
.gset   ldx #V_GUARD
        jsr BoardWr
        lda #0
        sta SCAN
        rts

.square cmp #NSQUARES
        bcs .move
        sta RSQ
        jsr RulesLegal
        lda MMASK
        and #$3F
        beq .next
        jsr RivalFacts
        lda #0
        sta RA
.act    ldx RA
        lda MMASK
        and RivalBit,x
        beq .no
        jsr RivalScore
        sta RS
        jsr RivalDice           ; a little chance: more for the plain rival
        ldx LV
        and RivalChance-1,x
        clc
        adc RS
        bcc .sum
        lda #255
.sum    cmp BSC
        bcc .no
        beq .no
        sta BSC                 ; the best yet
        lda RSQ
        ldx #V_BSQ
        jsr BoardWr
        lda RA
        ldx #V_BACT
        jsr BoardWr
.no     inc RA
        lda RA
        cmp #6
        bne .act
.next   inc SCAN
        rts

.move   ldx #V_BACT             ; every square is scored: make the move
        jsr BoardRd
        sta MSEL
        cmp #6
        bne .onsq
        lda #$86                ; end the turn, and say so
        ldx #V_NOTE
        jsr BoardWr
        jmp RulesApply
.onsq   lda CX                  ; keep where the cursor is
        pha
        lda CY
        pha
        ldx #V_BSQ
        jsr BoardRd
        pha
        and #7
        sta CX
        pla
        lsr
        lsr
        lsr
        sta CY
        jsr RulesCur
        jsr RulesLegal          ; what it costs, for RulesApply
        ldx #V_BACT             ; RulesLegal has no MSEL to spoil, but keep the choice plain
        jsr BoardRd
        sta MSEL
        jsr RulesApply
        jsr RulesCur
        jsr BoardRd
        and #$40
        beq .unseen
        lda MSEL                ; player 1 can see the square: the bottom line names it,
        ora #$C0
        ldx #V_NOTE
        jsr BoardWr
        pla                     ; and the cursor stays on it, to show the move
        pla
        jmp .again
.unseen lda MSEL                ; player 1 cannot: the bottom line says what and not where,
        ora #$80
        ldx #V_NOTE
        jsr BoardWr
        pla                     ; and the cursor goes back, and gives nothing away
        sta CY
        pla
        sta CX
.again  lda MSEL                ; after exploring, which is free, it thinks again
        bne .moved
        lda WINNER
        bne .moved
        lda #$FF
        sta SCAN
        lda #6
        sta MODE
.moved  rts

RivalBit    .byte $01, $02, $04, $08, $10, $20
RivalChance .byte 63, 1, 1
RivalPush   .byte 2, 3, 6
RivalNear   .byte 4, 5, 6, 13, 14, 15, 22, 23, 31     ; the squares within three steps of the rival's home

; RivalDice: A = a byte of chance. A 16-bit shift register.
        SUBROUTINE
RivalDice
        lda RND+1
        lsr
        lda RND
        ror
        eor RND+1
        sta RND+1
        ror
        eor RND
        sta RND
        eor RND+1
        sta RND+1
        rts

; RivalFacts: about square RSQ, after RulesLegal: NEAR, PUSHN, BYH and BORD.
        SUBROUTINE
RivalFacts
        lda RSQ                 ; steps from player 1's home, A6, taken from 12:
        lsr                     ; 7 - column + row
        lsr
        lsr
        clc
        adc #7
        sta NEAR
        lda RSQ
        and #7
        sta R1
        lda NEAR
        sec
        sbc R1
        sta NEAR
        ldx LV
        ldy RivalPush-1,x
        lda #0
.push   clc
        adc NEAR
        dey
        bne .push
        sta PUSHN
        ldy #0
        lda RSQ                 ; beside its own home, H1: G1 or H2
        cmp #HOME2-1
        beq .byh
        cmp #HOME2+8
        bne .nbyh
.byh    iny
.nbyh   sty BYH
        ldy #0
        ldx #3
.b      lda NB0,x               ; a square beside it that the rival has seen and player 1 holds
        and SEEB
        beq .nb
        lda NB0,x
        and #$30
        cmp EB
        bne .nb
        ldy #1
.nb     dex
        bpl .b
        sty BORD
        rts

; RivalScore: A = what choice RA on square RSQ is worth.
        SUBROUTINE
RivalScore
        lda RA
        bne .n0
        jsr Hidden              ; explore: 200, for it is free, and 6 for each square it would show
        sta R1
        asl
        adc R1
        asl
        adc #200
        rts
.n0     cmp #1
        bne .n1
        lda SQB                 ; claim: 50, more for better land, for being nearer player 1,
        and #$03
        tax
        lda RivalLand,x
        clc
        adc PUSHN
        ldx BORD                ; for touching player 1,
        beq .c1
        adc #10
.c1     ldx LV
        cpx #3
        bne .c2
        ldx BYH                 ; and, for the sharp rival, for guarding its home's edges
        beq .c2
        clc
        adc #20
.c2     rts
.n1     cmp #5
        bne .build
        jmp .attack
.build  lda RA                  ; a fort beside the home, when the home wants guarding, comes before all
        cmp #4                  ; but taking player 1's home
        bne .bsave
        lda BYH
        beq .bsave
        ldx #V_GUARD
        jsr BoardRd
        cmp #0
        beq .bsave
        lda #200
        rts
.bsave  ldx #V_SAVE             ; a building: next to nothing while saving
        jsr BoardRd
        cmp #0
        beq .spend
        lda #5
        rts
.spend  lda RA
        cmp #4
        beq .fort
        lda SQB                 ; a farm or a mine: 60, 30 more on its best land,
        and #$03
        clc
        adc #2                  ; plain suits choice 2, the farm; hill suits 3, the mine
        cmp RA
        bne .plain
        lda #90
        bne .base
.plain  lda #60
.base   ldx BORD                ; 20 less where player 1 could take it,
        beq .b1
        sec
        sbc #20
.b1     sta RS
        ldx #V_DIFF             ; and 10 for each gold a turn the rival makes over its food:
        jsr BoardRd             ; added for a farm, taken off for a mine
        ldx RA
        cpx #3
        bne .farm
        eor #$FF
        clc
        adc #1
.farm   tax
        bmi .less
        lda RS
        clc
        adc RivalTen,x
        rts
.less   eor #$FF
        tax
        inx
        lda RS
        sec
        sbc RivalTen,x
        bcs .b2
        lda #0
.b2     rts

.fort   lda BORD                ; a fort: only worth much on the border
        bne .edge
        lda #5
        ldx LV
        cpx #3
        bne .f0
        ldx BYH
        beq .f0
        lda #25
.f0     rts
.edge   lda #40
        ldx LV
        cpx #3
        bne .f0
        ldx BYH                 ; the sharp rival: 30 more beside its home,
        beq .f1
        lda #70
.f1     sta RS
        ldx #V_ETAX             ; and 30 more if player 1 has the gold to take the square now
        jsr BoardRd
        clc
        adc #R_ATTACK_BASE
        sta R1
        lda SQB
        and #$03
        cmp #$02
        bne .f2
        lda R1
        adc #R_ATTACK_WOOD-1    ; the carry is set
        sta R1
.f2     ldx #3
.f3     lda NB0,x
        and #$30
        cmp PB
        bne .f4
        lda R1
        clc
        adc #R_ATTACK_SUPPORT
        sta R1
.f4     dex
        bpl .f3
        lda PLAYER
        eor #$03
        tax
        lda GOLD-1,x
        cmp R1
        lda RS
        bcc .f5
        adc #29                 ; the carry is set
.f5     rts

.attack lda RSQ                 ; an attack: player 1's home beats everything
        cmp #HOME1
        bne .a0
        lda #255
        rts
.a0     lda #70                 ; 70, more for being nearer player 1,
        clc
        adc PUSHN
        sta RS
        lda SQB                 ; 30 for a farm or a mine,
        and #$0C
        beq .a1
        cmp #$0C
        beq .a1
        lda RS
        clc
        adc #30
        sta RS
.a1     lda LV
        cmp #3
        bne .a3
        lda BYH                 ; and for the sharp rival 60 for clearing its home's edges,
        beq .a2
        lda RS
        clc
        adc #60
        sta RS
.a2     ldx #V_SAVE             ; less 60 while it is saving
        jsr BoardRd
        cmp #0
        beq .a3
        lda RS
        sec
        sbc #60
        sta RS
.a3     lda RS
        rts

RivalLand .byte 70, 70, 60, 50
RivalTen  .byte 0, 10, 20, 30, 40, 50, 60, 70, 80, 90
