; Stake & Claim, the letters look test: the board of 8 squares by 6 in colour,
; with a blocky picture in every square. An 8K cartridge with a Superchip
; (F8SC), which gives 128 more bytes of memory. No kit.
;
; A line of the 2600 has time to give eight squares a colour each, or to
; draw shapes, and not both (../colour-test/README.md). So a square's lines
; take turns: lines of colour, then lines of picture in white on black.
;
; Colour lines. The background colour is stored eight times, once a square.
; Each store lands under a black grid line, which is the playfield in black.
;
; Picture lines. The playfield is 40 blocks across, 5 a square: 4 of picture
; and 1 of grid. Its three registers are written twice a line, once for each
; half of the screen. The bytes to write are worked out ahead, a row of
; squares a frame, while the picture is off, and kept in the Superchip.
;
; Inside a row of squares there is no waiting for a line's end: every line
; is counted, 76 cycles.
;
; NTSC, documented opcodes only.

        processor 6502
        include "vcs.h"

NSQUARES        = 48
HIDDEN          = 60            ; the tile for land not yet seen
HOME1           = 40            ; the home squares: A6 and H1
HOME2           = 7
NPICS           = 9             ; pictures, the blank one included
INK             = $0E           ; the pictures' colour
GRID            = $84           ; PF1 and PF2 for the grid: every fifth block
VB_TIM          = 43            ; picture off above the board
OS_TIM          = 35            ; and below it
TOP_LINES       = 5             ; black lines above the board
BOT_LINES       = 8             ; and below

; The Superchip: written at $F000-$F07F, read back at $F080-$F0FF.
; A picture row of a row of squares is five bytes, at row * 5 + picture row.
SC_W            = $F000
SC_R            = $F080
P1L             = 0             ; PF1 for the left half of the line
P2L             = 30            ; PF2 for the left half
P1R             = 60            ; PF1 for the right half
P2R             = 90            ; PF2 for the right half
PIC             = 120           ; the eight pictures of the row being worked out

        seg.u vars
        org $80
board   ds NSQUARES             ; a tile a square, row by row from the top
P0      ds 30                   ; PF0: the left half's in the high half of the byte, the right's in the low
bufTop  ds 8                    ; a row's eight top and bottom colours
bufBody ds 8                    ; and its eight colours between
CX      ds 1                    ; the cursor's square, 0-7 and 0-5
CY      ds 1
CYB     ds 1                    ; CY times 8
TOP     ds 1                    ; the cursor's top and bottom bar on this row: $FF or 0
SIDE    ds 1                    ; and its sides: $81 or 0
GI      ds 1                    ; the picture row being drawn, 0 to 29
FRAME   ds 1
JOY     ds 1                    ; the stick, 1 = pushed: bit 7 right, 6 left, 5 down, 4 up
JOYOLD  ds 1
BTN     ds 1                    ; 1 = pressed: bit 7 fire, 1 SELECT, 0 RESET
BTNOLD  ds 1
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
ROWC    ds 1                    ; the row of squares whose pictures are worked out this frame
CI      ds 1                    ; working out: the picture row's place, row * 5 + picture row
GB      ds 1                    ; picture row times NPICS
GC      ds 1
TMP     ds 1
T2      ds 1
ZPEND

        seg code
        org $F000
        ds 256, 0               ; the Superchip is here

; ---------------------------------------------------------------- tables
        include "tables.inc"
        include "sample.inc"
Mul5    .byte 0, 5, 10, 15, 20, 25
Mul8    .byte 0, 8, 16, 24, 32, 40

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

; COLOUR buf: a whole line of colour, from cycle 68 of the line before.
        MAC COLOUR
        jsr Wait12
        jsr Wait12
        STREAM {1}
        ENDM

; PICTURE: a line of picture, from cycle 68 of the line before to cycle 55
; of its own. Each register is written for the left half before the beam
; reaches it, and for the right half after the beam has left the left.
        MAC PICTURE
        ldx GI                  ; 71
        lda #0                  ; 73
        sta COLUBK              ; 76: black, as the line begins
        lda #INK                ; 2
        sta COLUPF              ; 5
        lda P0,x                ; 9
        sta PF0                 ; 12
        lda SC_R+P1L,x          ; 16
        sta PF1                 ; 19
        lda SC_R+P2L,x          ; 23
        sta PF2                 ; 26
        lda P0,x                ; 30
        asl
        asl
        asl
        asl                     ; 38
        sta PF0                 ; 41
        lda SC_R+P1R,x          ; 45
        sta PF1                 ; 48
        lda SC_R+P2R,x          ; 52
        sta PF2                 ; 55
        ENDM

; PICROW: a row of picture, two lines.
        MAC PICROW
        PICTURE
        bit TMP                 ; 58
        nop
        nop
        nop
        nop
        nop                     ; 68
        PICTURE
        ENDM

; AFTERPIC buf: the line of colour after a row of picture, from cycle 55
; of the picture's line: the grid back, in black, and on to the next row.
        MAC AFTERPIC
        lda #0                  ; 57
        sta PF0                 ; 60
        inc GI                  ; 65
        lda #GRID               ; 67
        sta PF1                 ; 70
        nop
        nop
        nop                     ; 76
        sta PF2                 ; 3
        lda #0                  ; 5
        sta COLUPF              ; 8
        nop
        nop
        nop
        nop                     ; 16
        STREAM {1}
        ENDM

; LOOK buf, table, n: a colour for square n of the row, in a black line.
        MAC LOOK
        ldx board+{3},y
        lda {2},x
        sta {1}+{3}
        ENDM

; PAIR a, tableA, b, tableB: A = the playfield bits of pictures a and b of
; the row being worked out, for one register.
        MAC PAIR
        lda SC_R+PIC+{1}
        clc
        adc GB
        tay
        lda {2},y
        sta TMP
        lda SC_R+PIC+{3}
        clc
        adc GB
        tay
        lda {4},y
        ora TMP
        ENDM

; ---------------------------------------------------------------- start
Reset   sei
        cld
        sta $FFF9               ; either bank will do: they are the same
        sta $FFF9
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
        sta ROWC
.first  jsr Compose             ; every row's pictures, before the first frame
        dec ROWC
        bpl .first
        lda #0
        sta ROWC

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
        jsr Compose             ; one row's pictures a frame
        inc ROWC
        lda ROWC
        cmp #6
        bcc .rowok
        lda #0
        sta ROWC
.rowok  jsr PlaceCursor
        lda #GRID
        sta PF1
        sta PF2
        lda #0
        sta PF0
        sta COLUPF              ; the grid is black
        sta CTRLPF
        sta COLUBK
        sta GRP0
        sta GI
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

; A row of squares, 30 lines. Y is the row's first square.
; Five black lines: look up the row's colours, and find the cursor.
Row     lda #0
        sta GRP0                ; the cursor's bottom bar, from the row above
        LOOK bufTop, ColTop, 0
        LOOK bufTop, ColTop, 1
        LOOK bufTop, ColTop, 2
        LOOK bufTop, ColTop, 3
        LOOK bufTop, ColTop, 4
        sta WSYNC
        LOOK bufTop, ColTop, 5
        LOOK bufTop, ColTop, 6
        LOOK bufTop, ColTop, 7
        LOOK bufBody, ColBody, 0
        LOOK bufBody, ColBody, 1
        sta WSYNC
        LOOK bufBody, ColBody, 2
        LOOK bufBody, ColBody, 3
        LOOK bufBody, ColBody, 4
        LOOK bufBody, ColBody, 5
        LOOK bufBody, ColBody, 6
        sta WSYNC
        LOOK bufBody, ColBody, 7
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
; 24 counted lines. Each begins at cycle 68 of the line before.
        jsr Wait12              ; the owner's colour, three lines. The first has the cursor's sides
        nop
        nop
        nop                     ; 10
        lda SIDE
        sta GRP0                ; 16
        STREAM bufTop
        COLOUR bufTop
        COLOUR bufTop
        PICROW                  ; five rows of picture, with the land's colour between
        AFTERPIC bufBody
        COLOUR bufBody
        PICROW
        AFTERPIC bufBody
        COLOUR bufBody
        PICROW
        AFTERPIC bufBody
        COLOUR bufBody
        PICROW
        AFTERPIC bufBody
        COLOUR bufBody
        PICROW
        AFTERPIC bufTop         ; the owner's colour again, three lines
        COLOUR bufTop
        COLOUR bufTop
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

; ---------------------------------------------------------------- the pictures
; Compose: work out the playfield bytes of row ROWC's five picture rows.
        SUBROUTINE
Compose ldx ROWC
        lda Mul5,x
        sta CI
        ldy Mul8,x
        ldx #0
.pic    stx T2                  ; the row's eight pictures
        lda board,y
        tax
        lda PicOf,x
        ldx T2
        sta SC_W+PIC,x
        iny
        inx
        cpx #8
        bne .pic
        lda #0
        sta GB
        lda #5
        sta GC
.row    ldx CI
        PAIR 0, T0L, 4, T0R
        sta P0,x
        PAIR 1, T1A, 2, T1B
        sta SC_W+P1L,x
        PAIR 2, T2A, 3, T2B
        sta SC_W+P2L,x
        PAIR 5, T1A, 6, T1B
        sta SC_W+P1R,x
        PAIR 6, T2A, 7, T2B
        sta SC_W+P2R,x
        inc CI
        lda GB
        clc
        adc #NPICS
        sta GB
        dec GC
        beq .out
        jmp .row
.out    rts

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
        adc #20
        cmp #60
        bcc Changed
        sbc #60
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
; and round again. The owner stays.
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
.seen   ldy #0                  ; Y = the owner times 20, A = the rest
        sec
.own    sbc #20
        bcc .rest
        pha
        tya
        adc #19                 ; carry is set: 20
        tay
        pla
        sec
        bcs .own
.rest   adc #20
        stx T2
        tax
        lda NextOf,x
        ldx T2
        cmp #$FF
        bne .add
        lda #HIDDEN
        bne Changed
.add    sty TMP
        clc
        adc TMP
        jmp Changed

        ECHO "free:", [$FFF8 - *]d, "bytes"

        org $FFFA
        .word Reset
        .word Reset
        .word Reset
