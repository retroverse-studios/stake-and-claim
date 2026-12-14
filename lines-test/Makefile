# Stake & Claim, the lines look test: the land of 8 squares by 6, with a display routine of its own on the lab kit
# `make` builds it, `make test` checks it in the kit's cycle-exact
# 6507, `make run` plays it in Stella, `make shot` saves a screenshot.

NAME     := linesboard
KIT      := ../kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(KIT)/src/*.inc)
TABLES   := $(GEN)/font.inc $(GEN)/glyphs.inc
SLICES   := 16
CHECK    := $(HOME)/.claude/skills/atari-2600/scripts/check.mjs

all: $(ROM)

$(GEN)/font.inc: $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_font.py $@
$(GEN)/glyphs.inc: tools/lines.py ../look-test/tools/board.py ../model/game.py ../model/rivals.py
	@mkdir -p $(GEN)
	$(PY) tools/lines.py $(GEN)

# The ROM must be exactly SLICES x 2K.
$(ROM): $(SRC) $(TABLES)
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); want=$$(( $(SLICES) * 2048 )); if [ $$size -ne $$want ]; then echo "FAIL: ROM is $$size bytes, not $$want"; exit 1; fi

test: $(ROM)
	$(PY) tests/test_lines.py

run: $(ROM)
	stella -bs 3E $(ROM)

shot: $(ROM)
	node $(CHECK) $(ROM) --cart 3E --frames 200
	$(PY) tools/shot_check.py build/$(NAME).png

.PHONY: all test run shot
