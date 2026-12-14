; Stake & Claim, the colour look test: the board of 8 squares by 6 in colour,
; on a plain 4K cartridge with the console's 128 bytes. No kit.
; It is here to be looked at, beside the one-colour look test.
;
; How a line of squares is coloured. The background colour is stored eight
; times on a line, once a square. A square is 20 colour clocks wide: 16 of
; colour and 4 of black, the grid, which is the playfield in black. Each
; store lands under a black grid line, so the change cannot be seen, and the
; grid gives every store a window of 4 clocks to land in. That is why the
; stores can be 6 or 7 cycles apart when a square is 6.67 cycles wide.
;
; A square is six bands of colour, top to bottom. The lines of a band read
; eight colours from one buffer while the eight for the next band are looked
; up into the other, two squares a line. A line has 76 cycles: 52 store the
; colours and 24 look up two more. There is no time for anything else, so
; there is no WSYNC inside a row of squares: every line is counted.
;
; NTSC, documented opcodes only.

        processor 6502
        include "vcs.h"

NSQUARES        = 48
HIDDEN          = 24            ; the tile for land not yet seen
HOME1           = 40            ; the home squares: A6 and H1
HOME2           = 7
VB_TIM          = 43            ; picture off above the board
OS_TIM          = 35            ; and below it
TOP_LINES       = 7             ; black lines above the board
BOT_LINES       = 12            ; and below

        seg.u vars
        org $80
board   ds NSQUARES             ; a tile a square, row by row from the top
bufA    ds 8                    ; a band's eight colours
bufB    ds 8                    ; and the next band's
CX      ds 1                    ; the cursor's square, 0-7 and 0-5
CY      ds 1
CYB     ds 1                    ; CY times 8
TOP     ds 1                    ; the cursor's top and bottom bar on this row: $FF or 0
SIDE    ds 1                    ; and its sides: $81 or 0
FRAME   ds 1
JOY     ds 1                    ; the stick, 1 = pushed: bit 7 right, 6 left, 5 down, 4 up
JOYOLD  ds 1
BTN     ds 1                    ; 1 = pressed: bit 7 fire, 1 SELECT, 0 RESET
BTNOLD  ds 1
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
TMP     ds 1
ZPEND

        seg code
        org $F000

; ---------------------------------------------------------------- tables
; The bands' tables are read with lda Band,x in counted lines, so they must
; not cross a page. They are first in the cartridge for that.
        include "bands.inc"
        IF >Band0 != >(* - 1)
            ECHO "the bands' tables cross a page"
            ERR
        ENDIF
        include "sample.inc"

; ---------------------------------------------------------------- macros
; STREAM buf: store the eight colours. Entered at cycle 16 of a line; the
; stores end at cycles 22, 28, 35, 42, 48, 55, 62 and 68.
        MAC STREAM
        lda {1}+0
        sta COLUBK
        lda {1}+1
        sta COLUBK
        lda {1}+2
        sta.w COLUBK
        lda {1}+3
        sta.w COLUBK
        lda {1}+4
        sta COLUBK
        lda {1}+5
        sta.w COLUBK
        lda {1}+6
        sta.w COLUBK
        lda {1}+7
        sta COLUBK
        ENDM

; FILL buf, table, n: look up the next band's colours for squares n and n+1
; of this row. Y is the row's first square. 24 cycles.
        MAC FILL
        ldx board+{3},y
        lda {2},x
        sta {1}+{3}
        ldx board+{3}+1,y
        lda {2},x
        sta {1}+{3}+1
        nop
        ENDM

; BAND read, write, table: four lines of a band, looking up the next.
        MAC BAND
        FILL {2}, {3}, 0
        STREAM {1}
        FILL {2}, {3}, 2
        STREAM {1}
        FILL {2}, {3}, 4
        STREAM {1}
        FILL {2}, {3}, 6
        STREAM {1}
        ENDM

; PLAIN buf: a line with nothing to look up.
        MAC PLAIN
        jsr Wait12
        jsr Wait12
        STREAM {1}
        ENDM

; FILLGAP table, n: the same look-up into bufA, in a black line.
        MAC FILLGAP
        ldx board+{2},y
        lda {1},x
        sta bufA+{2}
        ENDM

; ---------------------------------------------------------------- start
Reset   sei
        cld
        ldx #0
        txa
.clear  dex
        txs
        pha
        bne .clear
        jsr LoadSample
        lda #1
        sta RPT
        lda #5
        sta CY                  ; the cursor starts on your home, A6

; ---------------------------------------------------------------- a frame
Frame   lda #2
        sta VBLANK
        sta VSYNC
        sta WSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta VSYNC
        lda #VB_TIM
        sta TIM64T
        jsr Logic
        jsr Cursor              ; CYB, for the display
        jsr PlaceCursor
        lda #$84                ; the grid: every fifth playfield block
        sta PF1
        sta PF2
        lda #0
        sta PF0
        sta COLUPF              ; in black
        sta CTRLPF
        sta COLUBK
        sta GRP0
        lda #5
        sta NUSIZ0              ; the cursor: player 0 at double width, a square wide
.vb     lda INTIM
        bne .vb
        sta WSYNC
        sta VBLANK              ; A is 0: the picture on
        ldx #TOP_LINES
.top    sta WSYNC
        dex
        bne .top
        ldy #0
        sta WSYNC

; A row of squares, 29 lines. Y is the row's first square.
; Three black lines: look up the top band's colours, and find the cursor.
Row     lda #0
        sta GRP0                ; the cursor's bottom bar, from the row above
        FILLGAP Band0, 0
        FILLGAP Band0, 1
        FILLGAP Band0, 2
        FILLGAP Band0, 3
        sta WSYNC
        FILLGAP Band0, 4
        FILLGAP Band0, 5
        FILLGAP Band0, 6
        FILLGAP Band0, 7
        lda #0
        cpy CYB
        bne .nocur
        lda #$FF
.nocur  sta TOP
        and #$81
        sta SIDE
        sta WSYNC
        lda TOP                 ; 3
        sta GRP0                ; 6: the cursor's top bar, on this black line
        jsr Wait12              ; 18
        jsr Wait12              ; 30
        jsr Wait12              ; 42
        jsr Wait12              ; 54
        jsr Wait12              ; 66
        nop                     ; 68
; 25 counted lines. Each begins at cycle 68 of the line before.
        jsr Wait12              ; the top band's first line: the cursor's sides
        nop
        nop
        nop                     ; 10
        lda SIDE
        sta GRP0                ; 16
        STREAM bufA
        BAND bufA, bufB, Band1  ; and its other four
        BAND bufB, bufA, Band2
        BAND bufA, bufB, Band3
        BAND bufB, bufA, Band4
        BAND bufA, bufB, Band5
        PLAIN bufB              ; the bottom band
        PLAIN bufB
        PLAIN bufB
        PLAIN bufB
; A black line: the cursor's bottom bar.
        nop
        nop
        nop
        nop                     ; cycle 0 of the black line
        lda #0
        sta COLUBK              ; 5
        lda TOP
        sta GRP0                ; 11
        tya
        clc
        adc #8
        tay
        cpy #NSQUARES
        bcs .done
        sta WSYNC
        jmp Row
.done   sta WSYNC
        lda #0
        sta GRP0
        ldx #BOT_LINES
.bot    sta WSYNC
        dex
        bne .bot
        lda #2
        sta VBLANK
        lda #OS_TIM
        sta TIM64T
.os     lda INTIM
        bne .os
        sta WSYNC
        jmp Frame

Wait12  rts                     ; jsr and rts: 12 cycles

; ---------------------------------------------------------------- the cursor
; PlaceCursor: player 0 over the cursor's square. Two lines.
        SUBROUTINE
PlaceCursor
        ldx CX
        lda ColX,x
        sta WSYNC
        sec
.div    sbc #15
        bcs .div
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0
        sta RESP0
        sta WSYNC
        sta HMOVE
        rts
        IF >.div != >(* - 1)
            ECHO "PlaceCursor crosses a page"
            ERR
        ENDIF

; What PlaceCursor is given for each column. The routine puts the player a
; few clocks from the number it is given; these were set by measuring.
ColX    .byte 2, 22, 42, 62, 82, 102, 122, 142

; ---------------------------------------------------------------- the controls
        SUBROUTINE
LoadSample
        ldx #NSQUARES-1
.l      lda Sample,x
        sta board,x
        dex
        bpl .l
        rts

        SUBROUTINE
Logic   inc FRAME
        lda FRAME               ; the cursor is white, then black, so it shows on any colour
        and #$10
        beq .white
        lda #$00
        beq .col
.white  lda #$0E
.col    sta COLUP0
        lda SND                 ; a sound ends
        beq .read
        dec SND
        bne .read
        lda #0
        sta AUDV0
.read   lda JOY
        sta JOYOLD
        lda SWCHA
        eor #$FF
        and #$F0
        sta JOY
        lda BTN
        sta BTNOLD
        lda SWCHB
        eor #$FF
        and #$03
        sta BTN
        lda INPT4
        bmi .nofire
        lda BTN
        ora #$80
        sta BTN
.nofire lda BTNOLD              ; pressed now and not before
        eor #$FF
        and BTN
        sta TMP
        lsr
        bcc .noreset
        jmp LoadSample          ; RESET: the sample position again
.noreset
        lsr
        bcc .nosel
        jmp NextThing           ; SELECT
.nosel  lda TMP
        bpl .stick
        jmp NextOwner           ; fire
.stick  lda JOY
        bne .push
        lda #1
        sta RPT
.done   rts
.push   lda JOYOLD
        eor #$FF
        and JOY
        bne .first
        dec RPT                 ; held: move again after a wait
        bne .done
        lda #6
        bne .move
.first  lda #16
.move   sta RPT
        lda JOY
        bpl .nr                 ; bit 7: right
        lda CX
        cmp #7
        bcs .nr
        inc CX
.nr     bit JOY
        bvc .nl                 ; bit 6: left
        lda CX
        beq .nl
        dec CX
.nl     lda JOY
        and #$20                ; down
        beq .nd
        lda CY
        cmp #5
        bcs .nd
        inc CY
.nd     lda JOY
        and #$10                ; up
        beq .nu
        lda CY
        beq .nu
        dec CY
.nu     lda #0                  ; show the cursor white where it lands
        sta FRAME
        rts

; Cursor: X = the cursor's square. Sets CYB for the display.
        SUBROUTINE
Cursor  lda CY
        asl
        asl
        asl
        sta CYB
        ora CX
        tax
        rts

; NextOwner: nobody, you, the rival. Not land not yet seen, nor a home.
        SUBROUTINE
NextOwner
        jsr Cursor
        cpx #HOME1
        beq No
        cpx #HOME2
        beq No
        lda board,x
        cmp #HIDDEN
        beq No
        clc
        adc #8
        cmp #24
        bcc Changed
        sbc #24
Changed sta board,x
        lda #8                  ; a tap
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        bne Sound
No      lda #6                  ; a low note: not here
        sta AUDC0
        lda #24
        sta AUDF0
        lda #10
Sound   sta SND
        lda #6
        sta AUDV0
        rts

; NextThing: plain, hill, wood, water, a farm, a mine, a fort, not yet seen,
; and round again.
        SUBROUTINE
NextThing
        jsr Cursor
        cpx #HOME1
        beq No
        cpx #HOME2
        beq No
        lda board,x
        cmp #HIDDEN
        bne .seen
        lda #0
        beq Changed
.seen   and #$07
        cmp #6
        bne .next
        lda #HIDDEN
        bne Changed
.next   lda board,x
        clc
        adc #1
        bne Changed

        ECHO "free:", [$FFFA - *]d, "bytes"

        org $FFFA
        .word Reset
        .word Reset
        .word Reset
