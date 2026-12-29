; The report of the game, in slice SL_PACK, for code.inc: tools/report.py says
; what it holds, and makes the same one in Python (pack). It is every move,
; from the log the board keeps (BoardLog), written a bit after another, five
; to a letter. It always fits.
        SUBROUTINE
PackWork
        ldx QST
        cpx #QS_TEXT
        bcs .hop
        lda INTIM
        bmi .out
        cmp #PK_TICKS
        bcc .out
        jsr PkStep
        jmp PackWork
.hop    lda #SL_MESS
        jmp PkHop
.out    rts
PK_TICKS = 22                   ; the timer ticks for a turn: tests/test_report.py measures them

; PkStep: the next piece: what game it was, then a turn a piece, then the end.
        SUBROUTINE
PkStep  ldx PI
        bne .turn
        lda SET                 ; the edition and the land,
        lsr
        lsr
        and #$1F
        ora #PK_EDITION<<5
        ldy #8
        jsr PutB
        lda SET                 ; who the second player is: 0 a person, 1 easy, 2 normal, 3 hard,
        clc
        adc #2
        asl
        asl
        asl
        asl
        asl
        asl
        sta PV
        lda SET                 ; and no fog?
        and #$80
        lsr
        lsr
        ora PV
        ldy #3
        jsr PutB
        lda #3
        sta PI
        rts
.turn   txa                     ; a look round first?
        clc
        adc #L_LOOK-3
        tax
        jsr BoardRd
        cmp #$80
        bcs .move               ; there was nothing left to find
        ldy #1
        cmp #$40
        beq .none
        ora #$40                ; 1 and the square, to the top
        ldy #7
.none   asl
        cpy #7
        beq .put
        lda #0
.put    jsr PutB
.move   lda PI                  ; and what ended the turn
        clc
        adc #L_MOVE-3
        tax
        jsr BoardRd
        ldy #8
        jsr PutB
        ldx #V_LAST
        jsr BoardRd
        inc PI
        cmp PI
        bcs .out
.end    lda PNB                 ; that was the last: noughts to the end of the letter,
        cmp #5
        beq .whole
        lda #0
        ldy #1
        jsr PutB
        jmp .end
.whole  lda PCHK                ; and the check
        jsr PkLet
        ldx PN                  ; the game's own letter counts too
        inx
        stx PKLEN
        lda #0
        sta QI
        sta QK
        sta PKJ
        sta PKPH
        sta PKACC
        lda #8
        sta PKNB
        inc QST                 ; QS_TEXT
.out    rts

; PutB: Y bits, from the top of A.
        SUBROUTINE
PutB    sta PV
.bit    asl PV
        rol PACC
        dec PNB
        bne .on
        sty PY
        lda PACC
        and #$1F
        jsr PkLet
        lda PCHK                ; the check: five times what it was, and these
        asl
        asl
        adc PCHK
        adc PACC
        and #$1F
        sta PCHK
        lda #5
        sta PNB
        ldy PY
.on     dey
        bne .bit
        rts

; PkLet: A is the report's next letter.
PkLet   ldy #<SP_LET
        sty rp
        ldy #>SP_LET
        sty rp+1
        ldy PN
        inc PN
        ldx #RAM_QR
        jmp RamWr

        ECHO "slice", [SL_PACK]d, "the report:", [$F7F9 - *]d, "bytes free"
        ds [$F7F9 - *], $FF
PkHop   sta curslice            ; to slice A: the three slices of the code's screen have this at one address
        sta $3F
        jmp PackWork
