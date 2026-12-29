; The rooms, in room-number order. The kit starts in room 0, the title
; screen. Each room has a display routine of this cartridge's: the first two
; in the fixed slice, and the QR code's in its own.
RoomSlice  .byte SL_TITLE, SL_MENU, SL_CODE
RoomInitLo .byte <(TitleInit-1), <(BoardInit-1), <(CodeInit-1)
RoomInitHi .byte >(TitleInit-1), >(BoardInit-1), >(CodeInit-1)
RoomWorkLo .byte <(TitleWork-1), <(BoardWork-1), <(CodeWork-1)
RoomWorkHi .byte >(TitleWork-1), >(BoardWork-1), >(CodeWork-1)
RoomKernLo .byte <(TitleKernel-1), <(ColKernel-1), <(CodeKernel-1)
RoomKernHi .byte >(TitleKernel-1), >(ColKernel-1), >(CodeKernel-1)
