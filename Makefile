# Install Member so that the `member` command works from any directory.
# Your cards live in ~/.local/share/member and are never touched here.

PYTHON ?= python3
PREFIX ?= $(HOME)/.local

VENV = $(PREFIX)/opt/member
BIN = $(PREFIX)/bin

.DEFAULT_GOAL := help
.PHONY: help install uninstall

help:
	@echo "make install    Install, or update after changing the code"
	@echo "make uninstall  Remove the app (your cards are kept)"

install:
	$(PYTHON) -m venv "$(VENV)"
	"$(VENV)/bin/pip" install --quiet .
	mkdir -p "$(BIN)"
	ln -sf "$(VENV)/bin/member" "$(BIN)/member"
	@echo "Installed $(BIN)/member"
	@case ":$$PATH:" in \
		*":$(BIN):"*) ;; \
		*) echo "Warning: $(BIN) is not on your PATH. See README.md." ;; \
	esac

uninstall:
	rm -rf "$(VENV)"
	rm -f "$(BIN)/member"
	@echo "Uninstalled. Your cards have been kept."
