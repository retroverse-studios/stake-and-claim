; Stake & Claim, the look test: the board of 8 by 6 squares, each 12 dots by
; 10, drawn on the lab kit's 96 by 64 picture, with a cursor and a sample
; position from the model. It is here to be looked at: can the two realms,
; the land and the buildings be told apart at a glance?
; ../kit/KIT.md explains the kit.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0, where the kit starts: the board

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_KEEP_SELECT     = 1         ; SELECT changes what is on a square
KIT_DISPLAY_SWITCH  = 1         ; the left difficulty switch chooses scanlines or flicker

        include "kit_defs.inc"

ROOM_BOARD      = 0
RAM_BOARD       = 1             ; the RAM bank that holds the board, a byte a square
NSQUARES        = 48
HOME1           = 40            ; the home squares: A6, yours, and H1, the rival's
HOME2           = 7

LAMP            = $1C           ; the picture's colour on black, with the TV type switch at colour
PAPER           = $0E           ; the sheet and the ink, with it at black and white
INK             = $00

; Variables. The first few are used by the routines in the fixed slice.
        org ROOMZP
pbuf    ds 30                   ; two squares on their way to the picture: three columns of ten rows
PCOL    ds 1
PTOP    ds 1
PCNT    ds 1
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
        include "tiles.inc"
        include "sample.inc"
        ECHO "slice 0, the board:", [$F800 - *]d, "bytes free"

        org 1 * $800
        rorg $F000
        ds (SLICES - 2) * $800, $FF

        include "kit_fixed.inc"
