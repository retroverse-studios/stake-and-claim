# Stake & Claim, the game on the colour screen.
# `make` builds it, `make test` checks it in the kit's cycle-exact
# 6507, `make run` plays it in Stella, `make shot` saves screenshots and
# compares them with the model (and saves the report card's, to look at).

NAME     := stakecolour
KIT      := ../kit
GAME     := ../game
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(GAME)/src/rooms/*.inc $(KIT)/src/*.inc)
TABLES   := $(GEN)/font.inc $(GEN)/start.inc $(GEN)/hudtab.inc $(GEN)/qrtab.inc
SLICES   := 16
CHECK    := $(HOME)/.claude/skills/atari-2600/scripts/check.mjs

all: $(ROM)

$(GEN)/font.inc: $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_font.py $@
# The one-colour game's tables: the lands, the opening, every price, the title's picture.
$(GEN)/start.inc: $(GAME)/tools/gen.py ../look-test/tools/board.py ../model/game.py ../model/rivals.py
	@mkdir -p $(GEN)
	$(PY) $(GAME)/tools/gen.py $(GEN)
# The QR code's: the empty code, and what its sums need.
$(GEN)/qrtab.inc: tools/send.py tools/qr.py tools/report.py tools/screen.py ../model/game.py
	@mkdir -p $(GEN)
	$(PY) tools/send.py $@
$(GEN)/hudtab.inc: tools/screen.py $(GAME)/tools/gen.py ../model/game.py
	@mkdir -p $(GEN)
	$(PY) tools/screen.py $(GEN)

# The ROM must be exactly SLICES x 2K. The rules, the rival, the opening
# and the title screen are the one-colour game's files: src/ is searched
# first, then ../game/src.
$(ROM): $(SRC) $(TABLES)
	dasm src/main.asm -Isrc -I$(GAME)/src -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); want=$$(( $(SLICES) * 2048 )); if [ $$size -ne $$want ]; then echo "FAIL: ROM is $$size bytes, not $$want"; exit 1; fi

test: $(ROM)
	$(PY) tests/test_colour.py
	$(PY) tests/test_report.py

run: $(ROM)
	stella -bs 3E $(ROM)

shot: $(ROM)
	node $(CHECK) $(ROM) --cart 3E --frames 100
	cp build/$(NAME).png build/title.png
	$(PY) tools/title_check.py build/title.png
	node $(CHECK) $(ROM) --cart 3E --frames 150 --tap down@40-44 --tap fire@70-74
	cp build/$(NAME).png build/settings.png
	$(PY) tools/title_check.py --settings build/settings.png
	node $(CHECK) $(ROM) --cart 3E --frames 300 --tap fire@60
	$(PY) tools/shot_check.py build/$(NAME).png
	$(PY) tools/card_shot.py $(ROM) build/card.png

.PHONY: all test run shot
