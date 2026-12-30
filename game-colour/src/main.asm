; Stake & Claim, the game, on the colour screen of the HUD look test
; (../hud-test). The rules, the computer's player, the lands and the title
; screen are ../game's own files, read from there and not copied. What is
; new here is the picture and the controls: a display routine of this
; cartridge's for the board's room, the board drawn as pictures of
; playfield blocks, and bars in place of the text.
; ../kit/KIT.md explains the kit.

        processor 6502

DL_WAIT         = 8             ; nops before the right PF2 is stored: it must end at cycle 48
SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 1: the board and the controls
SL_RULES        = 1             ; the rules and the computer's player, reached through FAR
SL_TEXT         = 2             ; the bars and the opening position, reached through FART
SL_TITLE        = 3             ; room 0: the title screen, where the players and the land are chosen
SL_WORDS        = 4             ; the title's words, reached through FARW
SL_CARD         = 5             ; the report card's lines, reached the same way

SL_CODE         = 6             ; the report's QR code: its screen and its squares (code.inc),
SL_PACK         = 7             ; what it says (pack.inc),
SL_MESS         = 8             ; and that as the code's message (message.inc)

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_NO_DOTS         = 1
KIT_KEEP_SELECT     = 1
KIT_SCANLINES       = 1         ; the words under the QR code are steady: the only picture here that is the kit's own

        include "kit_defs.inc"
        include "consts.inc"
        include "qrtab.inc"

ROOM_TITLE      = 0
ROOM_BOARD      = 1
ROOM_CODE       = 2
RAM_BOARD       = 1             ; the RAM bank that holds the board, a byte a square
RAM_DL          = 2             ; and the one the display routine reads
RAM_QR          = 3             ; and the one the QR code is worked out in
NSQUARES        = 48
HOME1           = 40            ; the home squares: A6, player 1's, and H1, player 2's
HOME2           = 7


; A square's byte:
;   bits 0-1  the land: plain, hill, wood, water
;   bits 2-3  what is built: nothing, farm, mine, fort
;   bits 4-5  the owner: nobody, player 1, player 2
;   bit 6     player 1 has seen it        bit 7  player 2 has

; The computer's player keeps these in the board's RAM bank, after the squares.
V_BSQ           = 48            ; the best move so far: its square
V_BACT          = 49            ; and what to do there. 6: end the turn
V_ETAX          = 50            ; what player 1 pays on top for everything
V_DIFF          = 51            ; gold a turn less food a turn, held to 9 either way
V_SAVE          = 52            ; 1: saving up to take player 1's home
; And the game keeps these there.
V_CNT1          = 53            ; how many squares player 1 holds
V_CNT2          = 54            ; and player 2
V_NOTE          = 55            ; what the computer just did. Bit 7 set: something. Bits 0-2 the choice,
                                ; bit 6 player 1 can see the square
V_GUARD         = 56            ; 1: the sharp rival wants a fort beside its home
V_XPL           = 57            ; 1: the player has explored this turn. One explore a turn is free.
                                ; Bit 1: the turn that is ending has been counted for the report card
V_ALL           = 58            ; which players had seen the whole land when this turn began: $40 player 1, $80 player 2
V_LAZY          = 59            ; the turn is ending with nothing done: how many squares are still to be asked
                                ; whether something could have been done there (lazy.inc). 0: not, or it is known
V_LAST          = 60            ; the last turn in the log: twice the turn's number and the player's
; The log: every move of the game, for the report's QR code (pack.inc). A byte for each turn of each player:
L_LOOK          = 96            ; the square they looked round first. $40 none, $80 they had seen it all
L_MOVE          = 176           ; and what ended the turn. 0 nothing, or 1 + 48 times what (0 claim, 1 farm, 2 mine,
                                ; 3 fort, 4 attack) + the square
        IF (L_LOOK + 2*TURNS > L_MOVE) || (L_MOVE + 2*TURNS > 256)
            ECHO "the log has no room for this many turns"
            ERR
        ENDIF
; The report card's counts: eight for player 1 from V_ST, then player 2's.
V_ST            = 64
ST_LOOK         = 0             ; turns with a look round
ST_MISS         = 1             ; turns without, with something still unseen
ST_IDLE         = 2             ; turns ended with nothing done, when there was something to do and the means to do it
ST_TOOK         = 3             ; squares taken by force
ST_FARM         = 4             ; farms built,
ST_FRICH        = 5             ; and those of them on plain
ST_MINE         = 6             ; mines built,
ST_MRICH        = 7             ; and those on hill
V_END           = 80            ; when the game is over: the food left, player 1's and 2's, and the gold
V_INC           = 84            ; and the food a turn at the end, and the gold

; The display routine's RAM, bank RAM_DL. The board: a byte for each of its
; 126 TV lines, for each of the four playfield bytes of a line, and one for
; the line's colour. Each table is in a page of its own half, so an index
; never crosses a page.
DL              = $F000         ; PF1 left, then PF2 left, PF2 right, PF1 right: 128 apart
DLW             = $F400
DLCOL           = $F200         ; the colours
DLCOLW          = $F600
BLINES          = 126
; The bars: HUD_N bands, each six playfield bytes shown for a number of
; lines, with a colour for each half of the screen. Eight tables of HUD_N
; bytes, all in one page. They must be: a store to HUDW,x that crossed a
; page would first read the page before, and on this cartridge a read of an
; address RAM is written through writes whatever is on the bus. That put
; one colour over most of the board's lines until the tables were moved.
HUD_N           = 31
HUD             = $F300
HUDW            = HUD + $400
        IF 8*HUD_N > 256
            ECHO "the bars' tables are more than a page"
            ERR
        ENDIF
HColL           = HUD
HColR           = HUD + HUD_N
HA              = HUD + 2*HUD_N
HB              = HUD + 3*HUD_N
HC              = HUD + 4*HUD_N
HD              = HUD + 5*HUD_N
HE              = HUD + 6*HUD_N
HF              = HUD + 7*HUD_N
; The title's small letters, in the same page: six tables, one for each
; byte the two players show across a line, a byte for each of the 25 rows
; (five lines of five). Then the five lines' colours. Written through HudWr.
TXT             = HUD
TXT_STEP        = 32
TXTCOL          = HUD + 6*TXT_STEP
O_TXTCOL        = 6*TXT_STEP
; Where each table is from HUD, for HudWr.
O_CL            = 0
O_CR            = HUD_N
O_A             = 2*HUD_N
O_B             = 3*HUD_N
O_C             = 4*HUD_N
O_D             = 5*HUD_N
O_E             = 6*HUD_N
O_F             = 7*HUD_N
; The bands, from the last drawn to the first. A band of no lines ends a run.
HB_MARK         = 1             ; the bar under the chosen action
HB_MENU         = 2             ; the actions' pictures: ten bands of a line, the bottom row first, each row a dark line and a lit one
HB_DOTS         = 13            ; the price: a dot for each 1 over the fives
HB_FIVES        = 15            ; and a dash for each 5
HB_DIGIT        = 17            ; food and gold: ten bands of a line, as the menu's
HB_LOW          = 27            ; where the run under the board starts
HB_TURN         = 29            ; the turns left
HB_TOP          = 30            ; who is ahead, above the board

; Variables.
        org ROOMZP
pbuf    ds 30                   ; a square on its way to the picture. Between drawings, scratch
PCOL    ds 1                    ; (the title's picture uses these three)
PTOP    ds 1
PCNT    ds 1
hudlow  ds 1                    ; the first band under the board: HB_LOW, or one later on a frame that is a line lower (the filled picture)
        include "rooms/board_zp.inc"
BOARDZP_END
        IF BOARDZP_END > $F4
            ECHO "the room variables leave under 12 bytes for the stack, end at", BOARDZP_END
            ERR
        ENDIF
ZPEND   = BOARDZP_END

rp      = pA                    ; PutSq's pointer: the title's, which the board does not use
; BoardDraw's scratch, after the 21 bytes of its square.
PC      = pbuf+21               ; the column of the square being drawn
FREV    = pbuf+22               ; bit 7: its blocks are stored right to left
FHIGH   = pbuf+23               ; bit 7: in the high four bits
GC      = pbuf+24
PP      = pbuf+25               ; the square being drawn
TMPX    = pbuf+26
preg    = pbuf+27               ; which of the four playfield bytes the square is in
prow    = pbuf+28               ; its row of squares, times 21
pkeep   = pbuf+29               ; the bits of that byte that are another square's
pcnt    = pbuf+27               ; (HudClr's, when no square is being drawn)
TP      = FOOD                  ; the title's: where it has got to in its picture,
TQ      = GOLD                  ; and the word it is drawing
RIVAL   = PCNT                  ; bits 0-1: the rival last chosen, kept while player 2 is a person. Bit 7: no sound.
                                ; Bit 6, in the game: fire was tapped on the end of the turn, and a second tap ends it

; The title's display routine's own, while it draws.
krow    = pbuf+0                ; the row of small letters being shown, 0 to 24
kcnt    = pbuf+1                ; rows of this line still to show
kslot   = pbuf+2                ; the next line
ktmp    = pbuf+3
kend    = pbuf+4                ; the line the blocks stop before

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
TB      = pbuf+16               ; (the title's text: 12 characters)
FJ      = pbuf+28               ; where FarCall goes
; The computer's player, laid over TB.
LV      = pbuf+16               ; 1 plain, 2 shrewd, 3 sharp
RA      = pbuf+17               ; the choice being scored
NEAR    = pbuf+18               ; how near the square is to player 1's home: 0 to 12
PUSHN   = pbuf+19               ; that, times how hard this rival pushes
BYH     = pbuf+20               ; 1: the square is beside the rival's home
BORD    = pbuf+21               ; 1: the rival sees a square of player 1's beside it
RS      = pbuf+22               ; a score being made
; The bars' scratch, laid there too.
HP1     = pbuf+16               ; blocks on their way to the bars
HP2     = pbuf+17
HN      = pbuf+18
HPA     = pbuf+19               ; a price
HPC     = pbuf+20               ; and what it is paid in: 0 food, 1 gold
HT      = pbuf+21
HT2     = pbuf+22
HT3     = pbuf+23
HX      = pbuf+12
MM      = pbuf+24               ; the menu's pictures that show, as bits of its four bytes

        include "code_zp.inc"

; FAR label: call a routine in the rules' slice.
        MAC FAR
        lda #<{1}
        sta FJ
        lda #>{1}
        sta FJ+1
        ldy #SL_RULES
        jsr FarCall
        ENDM

; FART label: the same for the bars' slice.
        MAC FART
        lda #<{1}
        sta FJ
        lda #>{1}
        sta FJ+1
        ldy #SL_TEXT
        jsr FarCall
        ENDM

; FARW label: call a routine in slice Y.
        MAC FARW
        lda #<{1}
        sta FJ
        lda #>{1}
        sta FJ+1
        jsr FarCall
        ENDM

        seg code

        org SL_MENU * $800
        rorg $F000
        include "rooms/board.inc"
        include "boardtab.inc"
        ECHO "slice 0, the board:", [$F800 - *]d, "bytes free"

        org SL_RULES * $800
        rorg $F000
        include "rooms/rules.inc"
        include "rooms/rival.inc"
        include "rooms/lazy.inc"
        include "start.inc"
        ECHO "slice 1, the rules:", [$F800 - *]d, "bytes free"

        org SL_TEXT * $800
        rorg $F000
        include "rooms/hud.inc"
        include "hudtab.inc"
        include "rooms/seed.inc"
        ECHO "slice 2, the bars:", [$F800 - *]d, "bytes free"

        org SL_TITLE * $800
        rorg $F000
        include "rooms/title.inc"
        include "titletab.inc"
        ECHO "slice 3, the title:", [$F800 - *]d, "bytes free"

        org SL_WORDS * $800
        rorg $F000
        include "rooms/words.inc"
        include "titletext.inc"
        ECHO "slice 4, the title's words:", [$F800 - *]d, "bytes free"

        org SL_CARD * $800
        rorg $F000
        include "rooms/card.inc"
        include "rooms/change.inc"
        include "cardtab.inc"
        ECHO "slice 5, the report card:", [$F800 - *]d, "bytes free"
        IF CardSlot != WordsSlot
            ECHO "the card's lines and the title's words must start at one address"
            ERR
        ENDIF

        org SL_CODE * $800
        rorg $F000
        include "rooms/code.inc"

        org SL_PACK * $800
        rorg $F000
        include "rooms/pack.inc"

        org SL_MESS * $800
        rorg $F000
        include "rooms/message.inc"

        org 9 * $800
        rorg $F000
        ds (SLICES - 10) * $800, $FF

        include "kit_fixed.inc"
