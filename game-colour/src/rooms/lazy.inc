; RulesLazy: a turn has ended with nothing done. Was there something the
; player could have done, and paid for? If so it counts as idle on the report
; card. RulesLegal is asked of a few squares a frame, till one says yes or
; there are no more. V_LAZY is how many are left. TAX is still the player's.
LAZY_TICKS = 24                 ; for one square, and what the frame still has to do
        SUBROUTINE
RulesLazy
        jsr RulesBits
.sq     ldx #V_LAZY
        jsr BoardRd
        sec
        sbc #1
        sta RSQ
        jsr BoardWr
        jsr RulesLegal
        lda MMASK
        and #$3E                ; a claim, a farm, a mine, a fort or an attack
        bne .yes
        lda RSQ
        beq .out
        lda INTIM
        bmi .out
        cmp #LAZY_TICKS
        bcs .sq
.out    rts
.yes    lda #0
        ldx #V_LAZY
        jsr BoardWr
        ldx #V_ST+ST_IDLE
        lda PLAYER
        lsr
        bcs .p1
        ldx #V_ST+8+ST_IDLE
.p1     jsr BoardRd
        clc
        adc #1
        jmp BoardWr
