; The board's variables.
Q_SIZE  = 4
pA      ds 2                    ; the left square's tile: its left 8 dots
pA1     ds 2                    ; and its right 4
pB      ds 2                    ; the right square's
pB1     ds 2
TMP     ds 1
T2      = PCNT                  ; three that are done with before PutSquares needs its own
OW      = PCOL
SV      = PTOP                  ; a square's byte
CX      ds 1                    ; the cursor's square, 0-7 and 0-5
CY      ds 1
SEEDN   ds 1                    ; squares of the opening position laid out so far: 48 is all
DP      ds 1                    ; drawing the whole board: the next pair. 24: done
QN      ds 1                    ; pairs waiting to be drawn again
Q       ds Q_SIZE
TD      ds 1                    ; text to draw: bits 0 and 1 the top line's halves, 2 and 3 the bottom's
BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
PP      ds 1                    ; the pair being drawn
; the game
FOOD    ds 2                    ; player 1's store, and player 2's
GOLD    ds 2
TURN    ds 1                    ; 1 to TURNS
PLAYER  ds 1                    ; whose turn: 1 or 2
ACTS    ds 1                    ; actions left this turn
FRESH   ds 2                    ; the square each player took by force in their last turn; $FF: none
MODE    ds 1                    ; see board.inc
WINNER  ds 1                    ; bits 0-1 who (0: a draw), bits 4-5 how. $80: still to be counted
MMASK   ds 1                    ; the menu: bit n set if choice n is offered
MSEL    ds 1                    ; and the choice the bottom line shows
TAX     ds 1                    ; what the player pays on top for everything. When the game is over: player 1's squares
SET     ds 1                    ; bits 0-1 who player 2 is: 0 shrewd, 1 sharp, 2 a person, 3 plain. Bit 7: the bottom line says so
RND     ds 2                    ; the computer's dice
SCAN    ds 1                    ; the computer's thinking: the next square. $FF and $FE: getting ready
BSC     ds 1                    ; and its best score so far
ATK     ds 1                    ; what the menu's square costs to take. When the game is over: player 2's squares
