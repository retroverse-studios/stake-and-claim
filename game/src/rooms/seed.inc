; The opening position. In the text's slice, where there is room for the lands.

; SeedUnit: lay out 12 more squares of the opening position, on the land
; whose number is in SET.
        SUBROUTINE
SeedUnit
        lda SET                 ; bits 2-6: the land's number, so this is 4 times it
        and #$7C
        sta R2
        asl
        clc
        adc R2                  ; 12 times it, with the carry for the high byte
        tax
        lda #>Lands
        adc #0
        sta FJ+1
        txa
        clc
        adc #<Lands
        sta FJ
        bcc .ptr
        inc FJ+1
.ptr    lda #12
        sta R1
.l      lda SEEDN
        lsr
        lsr
        tay
        lda (FJ),y              ; the byte with this square's land
        sta R2
        lda SEEDN
        and #$03
        tax
        beq .got
.sh     lsr R2
        lsr R2
        dex
        bne .sh
.got    lda R2
        and #$03
        sta R2
        ldx SEEDN
        lda Start,x
        and #$C0
        beq .put
        lda SET                 ; two people: what one has seen both have
        and #$03
        cmp #$02
        beq .both
        lda #0
        beq .put
.both   lda #$C0
.put    ora Start,x
        ora R2
        jsr BoardWr
        inc SEEDN
        dec R1
        bne .l
        rts

        include "lands.inc"
