; The rules, as ../model/game.py has them. Every routine here is called
; from the board's slice through FAR, and does its work in one go.
;
; The numbers (R_..., Div3, TURNS, NACTS) are in start.inc, written from the
; model by tools/gen.py, so the two cannot drift apart.
;
; Menu choices, which are also the model's action numbers:
;   0 explore  1 claim  2 farm  3 mine  4 fort  5 attack  6 end turn  7 back

; RulesBits: PB = the owner bits of the player whose turn it is, EB = the other's.
        SUBROUTINE
RulesBits
        lda PLAYER
        asl
        asl
        asl
        asl
        sta PB
        eor #$30
        sta EB
        lda PB
        asl
        asl
        sta SEEB                ; $40 for player 1, $80 for player 2
        sta SEEM
        jsr RulesLevel
        bne .own
        lda #$C0                ; two people: what one sees both see
        sta SEEM
.own    rts

; RulesLevel: A = who player 2 is: 0 a person, 1 the plain rival, 2 the shrewd, 3 the sharp.
RulesLevel
        lda SET
        clc
        adc #2
        and #$03
        rts

; RulesCur: RSQ and X = the cursor's square.
RulesCur
        lda CY
        asl
        asl
        asl
        ora CX
        sta RSQ
        tax
        rts

; RulesTouch: carry set if a square beside the one Nbrs read belongs to the
; owner whose bits are in A.
        SUBROUTINE
RulesTouch
        sta R1
        ldx #3
.l      lda NB0,x
        and #$30
        cmp R1
        beq .yes
        dex
        bpl .l
        clc
        rts
.yes    sec
        rts

; RulesOpen: what can the player do on the cursor's square, and pay for?
; Sets MMASK, MSEL, TAX and, for a square of the other player's, ATK.
        SUBROUTINE
RulesOpen
        jsr RulesBits
        lda PB
        jsr Tally
        ldx TCNT
        lda Div3,x
        sta TAX
        jsr RulesCur
        jsr RulesLegal
        ldx #0                  ; the bottom line starts on the first choice offered
        lda MMASK
.first  lsr
        bcs .found
        inx
        bne .first
.found  stx MSEL
        lda #1
        sta MODE
        rts

; RulesLegal: what the player can do on square RSQ, and pay for, into MMASK.
; For a square of the other player's, ATK = what it costs to take. Wants
; RulesBits done and TAX set. Leaves the square in SQB and those beside it
; in NB0 to NB3.
        SUBROUTINE
RulesLegal
        ldx RSQ
        jsr Nbrs
        lda #$C0                ; END TURN and BACK are always there
        sta MMASK
        lda SQB
        and SEEB
        bne .seen
        lda NB0                 ; not yet seen: explore, if a square beside it is seen
        ora NB1
        ora NB2
        ora NB3
        and SEEB
        beq .jdone
        ldx #V_XPL              ; and the player has not explored yet this turn
        jsr BoardRd
        cmp #0
        bne .jdone
        lda #$C1
        sta MMASK
.jdone  jmp .done
.seen   lda SQB
        and #$30
        bne .owned
        lda SQB                 ; nobody's: claim, if it is not water, touches yours, and you have the food
        and #$03
        cmp #$03
        beq .jdone
        lda PB
        jsr RulesTouch
        bcc .jdone
        lda TAX
        clc
        adc #R_CLAIM_BASE
        sta R2
        ldx PLAYER
        lda FOOD-1,x
        cmp R2
        bcc .jdone
        lda #$C2
        sta MMASK
        bne .jdone
.owned  cmp PB
        bne .enemy
        lda SQB                 ; yours: build, if it is bare and not the home
        and #$0C
        bne .jdone
        lda RSQ
        cmp #HOME1
        beq .jdone
        cmp #HOME2
        beq .jdone
        lda TAX
        clc
        adc #R_FARM_COST
        sta R2
        ldx PLAYER
        lda GOLD-1,x
        cmp R2
        bcc .jdone
        lda #$CC                ; a farm or a mine
        sta MMASK
        inc R2
        lda GOLD-1,x
        cmp R2
        bcc .jdone
        lda #$DC                ; and a fort
        sta MMASK
        bne .jdone
.enemy  lda TAX                 ; the other player's: what it costs to take
        clc
        adc #R_ATTACK_BASE
        sta ATK
        lda SQB
        and #$03
        cmp #$02
        bne .nowood
        lda #R_ATTACK_WOOD
        jsr .more
.nowood lda SQB
        and #$0C
        cmp #$0C
        bne .nofort
        lda #R_ATTACK_FORT
        jsr .more
.nofort lda RSQ
        cmp #HOME1
        beq .home
        cmp #HOME2
        bne .nohome
.home   lda #R_ATTACK_HOME
        jsr .more
.nohome ldx #3                  ; and more for each square beside it that its owner holds
.sup    lda NB0,x
        and #$30
        cmp EB
        bne .nosup
        lda #R_ATTACK_SUPPORT
        jsr .more
.nosup  dex
        bpl .sup
        jsr RulesShield         ; a fort of its owner's beside it keeps it safe
        bcs .done
        lda PB                  ; attack, if it touches yours, was not taken last turn, and you have the gold
        jsr RulesTouch
        bcc .done
        lda PLAYER
        eor #$03
        tax
        lda FRESH-1,x
        cmp RSQ
        beq .done
        ldx PLAYER
        lda GOLD-1,x
        cmp ATK
        bcc .done
        lda #$E0
        sta MMASK
.done   rts
.more   clc
        adc ATK
        sta ATK
        rts

; RulesShield: carry set if the square Nbrs read, which is the other
; player's, has a fort of theirs beside it and is not a fort itself. Such a
; square cannot be taken while the fort stands.
        SUBROUTINE
RulesShield
        lda SQB
        and #$0C
        cmp #$0C
        beq .no
        lda EB
        ora #$0C
        sta R1
        ldx #3
.l      lda NB0,x
        and #$3C
        cmp R1
        beq .yes
        dex
        bpl .l
.no     clc
        rts
.yes    sec
        rts

; RulesApply: do choice MSEL (0 to 6) on the cursor's square. RulesOpen has
; said it is allowed, and left TAX and ATK.
        SUBROUTINE
RulesApply
        jsr RulesBits
        jsr RulesCur
        lda MSEL
        cmp #6
        bne .act
        lda #0                  ; end turn
        sta ACTS
        jmp .spent
.act    cmp #0
        bne .n0
        jsr RulesSee9           ; explore: once a turn, and the turn goes on
        lda #1
        ldx #V_XPL
        jsr BoardWr
        jmp .more
.n0     cmp #1
        bne .n1
        ldx PLAYER              ; claim
        lda FOOD-1,x
        sec
        sbc TAX
        sec
        sbc #R_CLAIM_BASE
        sta FOOD-1,x
        jsr RulesTake
        jmp .used
.n1     cmp #5
        beq .attack
        sec                     ; build: choice 2, 3, 4 is building 1, 2, 3
        sbc #1
        asl
        asl
        sta R1
        ldx PLAYER
        lda GOLD-1,x
        sec
        sbc TAX
        sec
        sbc #R_FARM_COST
        sta GOLD-1,x
        lda MSEL
        cmp #4
        bne .nofort
        dec GOLD-1,x            ; a fort is one more
.nofort ldx RSQ
        jsr BoardRd
        ora R1
        jsr BoardWr
        jmp .used
.attack ldx PLAYER
        lda GOLD-1,x
        sec
        sbc ATK
        sta GOLD-1,x
        lda RSQ
        cmp #HOME1
        beq .win
        cmp #HOME2
        beq .win
        sta FRESH-1,x           ; it cannot be taken straight back
        jsr RulesTake
        jmp .used
.win    ldx RSQ                 ; the home: the game is won
        jsr BoardRd
        jsr RulesGain
        ldx RSQ
        jsr BoardRd
        and #$CF
        ora PB
        jsr BoardWr
        lda PLAYER
        ora #$10
        sta WINNER
        lda #4
        sta MODE
        rts
.used   dec ACTS
.spent  lda ACTS
        bne .more
        lda #2
        sta MODE
        rts
.more   lda #0
        sta MODE
        rts

; RulesTake: square RSQ is the player's. What stood on it is lost. The
; squares beside it are seen.
        SUBROUTINE
RulesTake
        ldx RSQ
        jsr BoardRd
        jsr RulesGain
        ldx RSQ
        jsr BoardRd
        and #$C3
        ora PB
        ora SEEM
        jsr BoardWr
        ldx RSQ
        cpx #8
        bcc .a
        txa
        sec
        sbc #8
        tax
        jsr SeeSq
.a      ldx RSQ
        cpx #40
        bcs .b
        txa
        clc
        adc #8
        tax
        jsr SeeSq
.b      lda RSQ
        and #7
        beq .c
        ldx RSQ
        dex
        jsr SeeSq
.c      lda RSQ
        and #7
        cmp #7
        beq .d
        ldx RSQ
        inx
        jsr SeeSq
.d      rts

; RulesGain: the player gains a square whose byte was A. If it had an owner,
; that owner has one fewer.
        SUBROUTINE
RulesGain
        and #$30
        beq .mine
        lda PLAYER
        eor #$03
        clc
        adc #V_CNT1-1
        tax
        jsr BoardRd
        sec
        sbc #1
        jsr BoardWr
.mine   lda PLAYER
        clc
        adc #V_CNT1-1
        tax
        jsr BoardRd
        clc
        adc #1
        jmp BoardWr

; RulesSee9: square RSQ and the eight round it are seen.
        SUBROUTINE
RulesSee9
        lda RSQ
        and #7
        sta R1
        ldx RSQ
        jsr .three
        lda RSQ
        cmp #8
        bcc .nt
        sec
        sbc #8
        tax
        jsr .three
.nt     lda RSQ
        cmp #40
        bcs .nb
        clc
        adc #8
        tax
        jsr .three
.nb     rts
.three  jsr SeeSq               ; X and the squares left and right of it
        lda R1
        beq .l
        dex
        jsr SeeSq
        inx
.l      lda R1
        cmp #7
        beq .r
        inx
        jsr SeeSq
.r      rts

; RulesNext: the turn passes. After player 2's last turn the game is counted.
        SUBROUTINE
RulesNext
        lda PLAYER
        cmp #2
        bne .swap
        lda TURN
        cmp #TURNS
        bcc .inc
        lda #$80
        sta WINNER
        lda #4
        sta MODE
        rts
.inc    inc TURN
.swap   lda PLAYER
        eor #$03
        sta PLAYER
        tax
        lda #NACTS
        sta ACTS
        lda #$FF
        sta FRESH-1,x
        lda #0
        ldx #V_XPL
        jsr BoardWr
        jsr RulesBits
        lda PB
        jsr Tally
        ldx PLAYER              ; what the realm's squares give, up to the most a store holds
        lda FOOD-1,x
        clc
        adc TFOOD
        cmp #R_STORE_MAX+1
        bcc .f
        lda #R_STORE_MAX
.f      sta FOOD-1,x
        lda GOLD-1,x
        clc
        adc TGOLD
        cmp #R_STORE_MAX+1
        bcc .g
        lda #R_STORE_MAX
.g      sta GOLD-1,x
        jsr RulesLevel
        beq .person
        lda #0                  ; against the computer the cursor stays where the last move was made
        cpx #1
        beq .mode
        lda #$FF                ; and the computer starts to think
        sta SCAN
        lda #6
.mode   sta MODE
        rts
.person cpx #1                  ; two people: the cursor goes to the player's home
        bne .p2
        lda #0
        sta CX
        lda #5
        sta CY
        bne .go
.p2     lda #7
        sta CX
        lda #0
        sta CY
.go     lda #0
        sta MODE
        rts

; RulesCount1, RulesCount2: the game is over. Count each player's squares,
; a frame each, into TAX and ATK. If nobody took a home, the one with more
; squares wins; if they are level, the one with more in store.
        SUBROUTINE
RulesCount1
        lda #$10
        jsr Tally
        lda TCNT
        sta TAX
        lda #5
        sta MODE
        rts

RulesCount2
        lda #$20
        jsr Tally
        lda TCNT
        sta ATK
        lda #3
        sta MODE
        lda WINNER
        bpl .out                ; a home was taken: the winner is known
        lda TAX
        cmp ATK
        beq .level
        lda #$21
        bcs .set
        lda #$22
.set    sta WINNER
.out    rts
.level  lda FOOD
        clc
        adc GOLD
        sta R1
        lda FOOD+1
        clc
        adc GOLD+1
        sta R2
        lda R1
        cmp R2
        beq .draw
        lda #$31
        bcs .set
        lda #$32
        bne .set
.draw   lda #$30
        bne .set
