; Stake & Claim, the lines look test: the land of 8 squares by 6, each
; square a letter of playfield blocks in its owner's colour, with the land
; as a coloured bar under it. The lab kit gives the frame, the controls and
; the two lines of text; the board's 128 lines are drawn by a routine of
; this cartridge's. The way of drawing is County Seat's colour test's.
; It is here to be looked at, beside the other look tests.

        processor 6502

DL_WAIT         = 7             ; nops, and three cycles more, before the right PF2 is stored: it must end at cycle 48
SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0, where the kit starts: the board

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_NO_DOTS         = 1
KIT_SCANLINES       = 1         ; the kit's text is steady, with scanlines
KIT_KEEP_SELECT     = 1         ; SELECT changes what is on a square

        include "kit_defs.inc"

ROOM_BOARD      = 0
RAM_DL          = 1             ; the RAM bank the board's lines are read from
DL              = $F000         ; 512 bytes: 2 players, 4 playfield bytes, 64 rows
DLW             = $F400         ; the same, to write
BRD             = $F300         ; and the board, a byte a square
BRDW            = $F700
NSQ             = 48
HOME1           = 40            ; A6
HOME2           = 7             ; H1

; Variables. The first few are used by routines in the fixed slice.
        org ROOMZP
pbuf    ds 16                   ; a square on its way to the lines: 8 rows player 1's, 8 player 2's
preg    ds 1                    ; which of the four playfield bytes it is in
prow    ds 1                    ; its row of squares, times 8
pkeep   ds 1                    ; the bits of that byte that are another square's
pcnt    ds 1
rp      ds 2
colW    ds 1                    ; this frame's colours, 0 while the board is being laid out:
colE    ds 1                    ; player 1, player 2,
colN    ds 1                    ; the cursor,
colT0   ds 1                    ; and plain, hill, wood and water
colT1   ds 1
colT2   ds 1
colT3   ds 1
        include "rooms/board_zp.inc"
BOARDZP_END
        IF BOARDZP_END > $F4
            ECHO "the room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = BOARDZP_END

        seg code

        org SL_MENU * $800
        rorg $F000
        include "rooms/board.inc"
        include "glyphs.inc"
        include "sample.inc"
        ECHO "slice 0, the board:", [$F800 - *]d, "bytes free"

        org 1 * $800
        rorg $F000
        ds (SLICES - 2) * $800, $FF

        include "kit_fixed.inc"
