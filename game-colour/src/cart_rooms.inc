; The rooms, in room-number order. The kit starts in room 0, the title
; screen, which uses the kit's picture. The board has a display routine of
; its own, in the fixed slice.
RoomSlice  .byte SL_TITLE, SL_MENU
RoomInitLo .byte <(TitleInit-1), <(BoardInit-1)
RoomInitHi .byte >(TitleInit-1), >(BoardInit-1)
RoomWorkLo .byte <(TitleWork-1), <(BoardWork-1)
RoomWorkHi .byte >(TitleWork-1), >(BoardWork-1)
RoomKernLo .byte 0, <(ColKernel-1)
RoomKernHi .byte 0, >(ColKernel-1)
