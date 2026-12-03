PYTHON ?= python3
SOURCE ?= examples/vector_a.asm
BINARY ?= program.bin
DUMP ?= dump.xml
FIRST ?= 200
LAST ?= 205

.PHONY: test asm run demo

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

asm:
	PYTHONPATH=src $(PYTHON) -m uvm.asm_cli $(SOURCE) $(BINARY) --test

run:
	PYTHONPATH=src $(PYTHON) -m uvm.vm_cli $(BINARY) $(DUMP) \
	    --range $(FIRST) $(LAST)

demo: asm run
	cat $(DUMP)
