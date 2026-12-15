; The board's variables. The title screen borrows some of them.
Q_SIZE  = 4
pA      ds 2                    ; (the title's: where its picture is)



TMP     ds 1
T2      = PCNT
OW      = PCOL
SV      = PTOP                  ; a square's byte
CX      ds 1                    ; the cursor's square, 0-7 and 0-5
CY      ds 1
SEEDN   ds 1                    ; squares of the opening position laid out so far: 48 is all
DP      ds 1                    ; drawing the whole board: the next square. 48: done
QN      ds 1                    ; squares waiting to be drawn again
TD      = QN                    ; (the title's: text to draw)
Q       ds Q_SIZE
BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
LIT     ds 1                    ; 1 once the whole board has been drawn: the colours are on
CROW    ds 1                    ; rows of squares whose lines are still to be coloured
SWLAST  ds 1                    ; the switches when the colours were last set: 8 colour (0 black and white), $40 filled (0 striped)
ACT     ds 1                    ; the action the marker is under, 0-6
FH      ds 1                    ; fire: 0 up, 1 held, 2 held and the menu moved
FL      ds 1                    ; frames a changed square still flashes
FSQ     ds 1                    ; that square
HDIRT   ds 1                    ; bars to draw again: 1 colours, 2 the top, 4 numbers, 8 price, $10 marker, $20 menu, $80 clear.
                                ; $40: first ask the rules what can be done on the cursor's square
MPH     ds 1                    ; which half of the menu's bytes is written next: 0 or 10
CPH     ds 1                    ; where the colours have got to: 0, not started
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
MSEL    ds 1                    ; the choice the rules are asked to make
TAX     ds 1                    ; what the player pays on top for everything. When the game is over: player 1's squares
SET     ds 1                    ; bits 0-1 who player 2 is: 0 shrewd, 1 sharp, 2 a person, 3 plain. Bits 2-6 the land
RND     ds 2                    ; the computer's dice
SCAN    ds 1                    ; the computer's thinking: the next square. $FF and $FE: getting ready
BSC     ds 1                    ; and its best score so far
ATK     ds 1                    ; what the menu's square costs to take. When the game is over: player 2's squares
