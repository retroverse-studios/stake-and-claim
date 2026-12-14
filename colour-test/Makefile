# Stake & Claim, the colour look test: the board of 8 by 6 squares in colour,
# with a display routine of its own, on a plain 4K cartridge.
# `make` builds it, `make test` checks it, `make run` plays it in Stella,
# `make shot` saves a screenshot.

NAME     := colourboard
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
CHECK    := $(HOME)/.claude/skills/atari-2600/scripts/check.mjs

all: $(ROM)

$(GEN)/bands.inc: tools/colour.py ../look-test/tools/board.py ../model/game.py ../model/rivals.py
	@mkdir -p $(GEN)
	$(PY) tools/colour.py $(GEN)

$(ROM): src/colour.asm $(GEN)/bands.inc
	dasm src/colour.asm -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 4096 ]; then echo "FAIL: ROM is $$size bytes, not 4096"; exit 1; fi

test: $(ROM)
	$(PY) tests/test_colour.py

run: $(ROM)
	stella $(ROM)

shot: $(ROM)
	node $(CHECK) $(ROM) --frames 120

.PHONY: all test run shot
