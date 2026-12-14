; The board's variables.
Q_SIZE  = 4
pA      ds 2                    ; the left square's tile: its left 8 dots
pA1     ds 2                    ; and its right 4
pB      ds 2                    ; the right square's
pB1     ds 2
TMP     ds 1
T2      ds 1
OW      ds 1
SV      ds 1                    ; a square's byte
CX      ds 1                    ; the cursor's square, 0-7 and 0-5
CY      ds 1
SEEDN   ds 1                    ; squares of the sample laid out so far: 48 is all
DP      ds 1                    ; drawing the whole board: the next pair. 24: done
QN      ds 1                    ; pairs waiting to be drawn again
Q       ds Q_SIZE
TD      ds 1                    ; text to draw: bits 0 and 1 the top line's halves, 2 and 3 the bottom's
BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
FOG     ds 1                    ; the right difficulty switch as last read: bit 7 set shows everything
PP      ds 1                    ; the pair being drawn
TB      ds 12                   ; half a line of text
