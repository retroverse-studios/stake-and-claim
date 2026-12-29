; The variables of the room that shows the report's QR code (code.inc), and
; of what makes it (pack.inc, message.inc). They lie over the board's and the
; title's, but for what those need again: RIVAL, WINNER, SET and RND.
QEC     = pbuf                  ; the 20 bytes that correct a block, while they are worked out, and one more
QF0     = t0                    ; 2 bytes: where the right column's fixed squares are listed,
QF1     = t0+2                  ; and the left one's,
QM0     = t0+4                  ; and the dot of each in its strip
QM1     = t0+5
QLINE   = t0+6                  ; the display routine's
QHOLD   = t0+7
QST     = CX+0                  ; what is being done: QS_WORDS on
QI      = CX+1                  ; how far it has got
QK      = CX+2                  ; the byte of the code, or the block of the message
QB      = CX+3                  ; its bits, as they go
QROW    = CX+4                  ; the walk: the row of squares, from the bottom,
QS      = CX+5                  ; 0 the right of its two columns, 1 the left,
QDIR    = CX+6                  ; 0 up, 1 down,
QC      = CX+7                  ; and which the right one is
QCNT    = CX+8
QT      = CX+9                  ; short-lived
QT2     = CX+10
PKJ     = CX+11                 ; the next letter of the report
PKLEN   = CX+12                 ; and how many there are, with the game's own and the check
PKACC   = CX+13                 ; the message: bits on their way to a byte
PKNB    = CX+14                 ;   how many it still wants
PKLO    = CX+15                 ;   the bits being put, from the top of PKHI on
PKHI    = CX+16
PKPH    = CX+17                 ;   and which part comes next
CODEZP_END = CX+18
        IF (CODEZP_END > WINNER) || (QEC + 21 > RIVAL)
            ECHO "the code's variables run past the places found for them"
            ERR
        ENDIF

; pack.inc's own, over QEC's: it is done with them before that begins
PN      = QEC                   ; letters written
PACC    = QEC+1                 ; bits on their way to a letter,
PNB     = QEC+2                 ;   and how many it still wants
PCHK    = QEC+3                 ; the check
PV      = QEC+4                 ; the bits being put, from the top
PY      = QEC+5
PI      = QEC+6                 ; the turn: twice its number and the player's

; In the RAM bank RAM_QR, once the kit's picture has been cleared
SP_LET  = $F200                 ; the report's letters, after the game's own: 0 to 31 each
MSG_PAGE = $F3                  ; the code's message, 156 bytes, and its correction, 40

QS_WORDS = 0                    ; the two lines of text
QS_COPY = 1                     ; the display routine and the empty code to the RAM (code.inc)
QS_PACK = 2                     ; the report (pack.inc)
QS_TEXT = 3                     ; the message (message.inc),
QS_FIX  = 4                     ;   and its correction
QS_WALK = 5                     ; the message's squares, a few at a time (code.inc)
QS_DONE = 6
