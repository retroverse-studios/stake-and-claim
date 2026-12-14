; The rooms, in room-number order. The kit starts in room 0.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(BoardInit-1)
RoomInitHi .byte >(BoardInit-1)
RoomWorkLo .byte <(BoardWork-1)
RoomWorkHi .byte >(BoardWork-1)
RoomKernLo .byte 0
RoomKernHi .byte 0
