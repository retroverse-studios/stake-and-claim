; The rooms, in room-number order. The kit starts in room 0. The board has
; a display routine of its own, in the fixed slice.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(BoardInit-1)
RoomInitHi .byte >(BoardInit-1)
RoomWorkLo .byte <(BoardWork-1)
RoomWorkHi .byte >(BoardWork-1)
RoomKernLo .byte <(ColKernel-1)
RoomKernHi .byte >(ColKernel-1)
