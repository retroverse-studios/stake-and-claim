# Stake & Claim, the letters look test: the board in colour with a blocky
# picture in every square, on an 8K cartridge with a Superchip (F8SC).
# `make` builds it, `make test` checks it, `make run` plays it in Stella,
# `make shot` saves a screenshot.

NAME     := lettersboard
ROM      := build/$(NAME).bin
BANK     := build/bank.bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
CHECK    := $(HOME)/.claude/skills/atari-2600/scripts/check.mjs

all: $(ROM)

$(GEN)/tables.inc: tools/letters.py ../look-test/tools/board.py ../model/game.py ../model/rivals.py
	@mkdir -p $(GEN)
	$(PY) tools/letters.py $(GEN)

# The test fits one bank of 4K. The cartridge is that bank twice, so it
# does not matter which of the two the console starts in.
$(ROM): src/letters.asm $(GEN)/tables.inc
	dasm src/letters.asm -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$(BANK) -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $(BANK)); if [ $$size -ne 4096 ]; then echo "FAIL: the bank is $$size bytes, not 4096"; exit 1; fi
	cat $(BANK) $(BANK) > $@

test: $(ROM)
	$(PY) tests/test_letters.py

run: $(ROM)
	stella -bs F8SC $(ROM)

shot: $(ROM)
	node $(CHECK) $(ROM) --frames 120

.PHONY: all test run shot
