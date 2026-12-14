; Stake & Claim, the game, on the lab kit. Two realms on a board of 8 squares
; by 6; two people pass one stick. The rules are ../model/game.py's, and
; tests/test_game.py holds the cartridge to them move by move.
; ../kit/KIT.md explains the kit.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 1: the board, its picture and the controls
SL_RULES        = 1             ; the rules and the computer's player, reached through FAR
SL_TEXT         = 2             ; the text, reached through FART
SL_TITLE        = 3             ; room 0: the title screen

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_NO_DOTS         = 1
KIT_KEEP_SELECT     = 1
KIT_DISPLAY_SWITCH  = 1         ; the left difficulty switch chooses scanlines or flicker

        include "kit_defs.inc"

ROOM_TITLE      = 0
ROOM_BOARD      = 1
RAM_BOARD       = 1             ; the RAM bank that holds the board, a byte a square
NSQUARES        = 48
HOME1           = 40            ; the home squares: A6, player 1's, and H1, player 2's
HOME2           = 7

LAMP            = $1C           ; the picture's colour on black, with the TV type switch at colour
PAPER           = $0E           ; the sheet and the ink, with it at black and white
INK             = $00

; A square's byte:
;   bits 0-1  the land: plain, hill, wood, water
;   bits 2-3  what is built: nothing, farm, mine, fort
;   bits 4-5  the owner: nobody, player 1, player 2
;   bit 6     player 1 has seen it        bit 7  player 2 has
; Two people share one screen, so what one has seen both have. Against the
; computer each side has its own, and the picture shows player 1's.

; The computer's player keeps these in the board's RAM bank, after the squares.
V_BSQ           = 48            ; the best move so far: its square
V_BACT          = 49            ; and what to do there. 6: end the turn
V_ETAX          = 50            ; what player 1 pays on top for everything
V_DIFF          = 51            ; gold a turn less food a turn, held to 9 either way
V_SAVE          = 52            ; 1: saving up to take player 1's home
; And the game keeps these there.
V_CNT1          = 53            ; how many squares player 1 holds
V_CNT2          = 54            ; and player 2
V_GUARD         = 56            ; 1: the sharp rival wants a fort beside its home
V_XPL           = 57            ; 1: the player has explored this turn. One explore a turn is free
V_NOTE          = 55            ; what the computer just did, for the bottom line. 0: nothing to say.
                                ; Bits 0-2 the choice, bit 6 player 1 can see the square, bit 7 set

; Variables.
        org ROOMZP
pbuf    ds 30                   ; two squares on their way to the picture. Between drawings, scratch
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

; Scratch, laid over pbuf. Nothing here lasts from one frame to the next.
NB0     = pbuf+0                ; the squares north, east, south and west of one, from Nbrs.
NB1     = pbuf+1                ; 0 for one off the board
NB2     = pbuf+2
NB3     = pbuf+3
SQB     = pbuf+4                ; and the square itself
TCNT    = pbuf+5                ; from Tally: an owner's squares,
TFOOD   = pbuf+6                ; the food they give a turn,
TGOLD   = pbuf+7                ; and the gold
TOWN    = pbuf+8
PB      = pbuf+9                ; the owner bits of the player whose turn it is
EB      = pbuf+10               ; and of the other
RSQ     = pbuf+11               ; the square a rule is about
R1      = pbuf+12
R2      = pbuf+13
SEEB    = pbuf+14               ; the player's bit of a square's byte that says they have seen it
SEEM    = pbuf+15               ; the bits a square gets when the player sees it
TB      = pbuf+16               ; half a line of text: 12 characters
FJ      = pbuf+28               ; where FarCall goes
; The computer's player, laid over TB: it draws no text.
LV      = pbuf+16               ; 1 plain, 2 shrewd, 3 sharp
RA      = pbuf+17               ; the choice being scored
NEAR    = pbuf+18               ; how near the square is to player 1's home: 0 to 12
PUSHN   = pbuf+19               ; that, times how hard this rival pushes
BYH     = pbuf+20               ; 1: the square is beside the rival's home
BORD    = pbuf+21               ; 1: the rival sees a square of player 1's beside it
RS      = pbuf+22               ; a score being made

; FAR label: call a routine in the rules' slice.
        MAC FAR
        lda #<{1}
        sta FJ
        lda #>{1}
        sta FJ+1
        ldy #SL_RULES
        jsr FarCall
        ENDM

; FART label: the same for the text's slice.
        MAC FART
        lda #<{1}
        sta FJ
        lda #>{1}
        sta FJ+1
        ldy #SL_TEXT
        jsr FarCall
        ENDM

        seg code

        org SL_MENU * $800
        rorg $F000
        include "rooms/board.inc"
        include "tiles.inc"
        ECHO "slice 0, the board:", [$F800 - *]d, "bytes free"

        org SL_RULES * $800
        rorg $F000
        include "rooms/rules.inc"
        include "rooms/rival.inc"
        include "start.inc"
        ECHO "slice 1, the rules:", [$F800 - *]d, "bytes free"

        org SL_TEXT * $800
        rorg $F000
        include "rooms/text.inc"
        include "rooms/seed.inc"
        ECHO "slice 2, the text:", [$F800 - *]d, "bytes free"

        org SL_TITLE * $800
        rorg $F000
        include "rooms/title.inc"
        include "titlepic.inc"
        ECHO "slice 3, the title:", [$F800 - *]d, "bytes free"

        org 4 * $800
        rorg $F000
        ds (SLICES - 5) * $800, $FF

        include "kit_fixed.inc"
