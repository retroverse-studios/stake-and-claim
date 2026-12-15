; Stake & Claim, the HUD look test: the lines look test's board, and where
; the kit's two lines of text were, numbers, prices and a menu made of the
; same playfield blocks. The lab kit gives the frame, the controls and the
; timing; all 160 lines of the picture are drawn by a routine of this
; cartridge's. The way of drawing is County Seat's colour test's.
; It is here to be looked at, beside the other look tests.

        processor 6502

DL_WAIT         = 7             ; nops, and three cycles more, before the right PF2 is stored: it must end at cycle 48
SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0, where the kit starts: the board

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_NO_DOTS         = 1
KIT_SCANLINES       = 1
KIT_KEEP_SELECT     = 1         ; SELECT does nothing here: the kit is not to use it

        include "kit_defs.inc"

ROOM_BOARD      = 0
RAM_DL          = 1             ; the RAM bank the board's lines are read from
DL              = $F000         ; 512 bytes: 2 players, 4 playfield bytes, 64 rows
DLW             = $F400         ; the same, to write
BRD             = $F300         ; the board, a byte a square
BRDW            = $F700
; The bars: HUD_N bands, each six playfield bytes shown for a number of
; lines, with a colour for each half of the screen. Nine tables of HUD_N
; bytes, a page of their own.
HUD_N           = 28
HUD             = $F200
HUDW            = $F600
HA              = HUD
HB              = HUD + HUD_N
HC              = HUD + 2*HUD_N
HD              = HUD + 3*HUD_N
HE              = HUD + 4*HUD_N
HF              = HUD + 5*HUD_N
HLines          = HUD + 6*HUD_N
HColL           = HUD + 7*HUD_N
HColR           = HUD + 8*HUD_N
; The bands, from the last drawn to the first. A band of no lines ends a run.
HB_MARK2        = 1             ; the bar under the chosen action
HB_MENU         = 2             ; the actions' pictures: ten bands of a line, the bottom row first, each row a dark line and a lit one
HB_PRICE        = 13            ; the price: dots and dashes
HB_DIGIT        = 15            ; food and gold: ten bands of a line, as the menu's
HB_LOW          = 25            ; where the run under the board starts
HB_TOP          = 27            ; the turns left, above the board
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
hudlow  ds 1                    ; the first band under the board: one later on a frame that is a line lower
shiftf  ds 1                    ; bit 7: this frame the board is a line lower (the filled picture)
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
