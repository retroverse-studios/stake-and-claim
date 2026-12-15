; The board's variables.
Q_SIZE  = 6
TMP     ds 1
TMPX    ds 1
TMP2    ds 1
GC      ds 1
SV      ds 1                    ; a square's byte
CX      ds 1                    ; the cursor's square, 0-7 and 0-5
CY      ds 1
SEEDN   ds 1                    ; squares of the sample laid out so far: 48 is all
DP      ds 1                    ; drawing the whole board: the next square. 48: done
QN      ds 1                    ; squares waiting to be drawn again
Q       ds Q_SIZE
BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
PP      ds 1                    ; the square being drawn
PC      ds 1                    ; its column
FREV    ds 1                    ; bit 7: its blocks are stored right to left
FHIGH   ds 1                    ; bit 7: in the high four bits
ACT     ds 1                    ; the chosen action, 0-6
WHO     ds 1                    ; whose turn: 0 player 1, 1 player 2
TURN    ds 1                    ; turns left, 40 down to 1
STF     ds 2                    ; food, each player's
STG     ds 2                    ; gold
HDIRT   ds 1                    ; bars to draw again: 1 colours, 2 turns, 4 numbers, 8 price, $10 marker, $20 menu, $40 what the menu shows, $80 clear
FL      ds 1                    ; frames a changed square still flashes
FSQ     ds 1                    ; that square
HP1     ds 1                    ; the price's blocks on their way to the bars
HP2     ds 1
HN      ds 1
HPA     ds 1                    ; the price
HPC     ds 1                    ; and what it is paid in: 0 food, 1 gold
BWLAST  ds 1                    ; the TV type switch when the colours were last set: 8 colour, 0 black and white
FLAST   ds 1                    ; and the left difficulty switch: $40 filled, 0 striped
FH      ds 1                    ; fire: 0 up, 1 held, 2 held and the menu moved
CPH     ds 1                    ; where the colours have got to: 0, not started
MPH     ds 1                    ; which half of the menu's bytes is written next: 0 or 20
LA      ds 1                    ; the action being asked about
NV      ds 1                    ; what it would make of the square
MM      ds 4                    ; the menu's letters that show, as bits of its four bytes
