ifeq ($(OS),Windows_NT)
	override EXT := exe
	override EXTRA_FLAGS := -C link-arg=/DEBUG:NONE
else
	override EXT := bin
	override EXTRA_FLAGS :=
endif

override OUTPUT_FOLDER := ../commands

FLAGS := -C opt-level=3 -C target-cpu=native -C lto=fat -C strip=symbols -C panic=abort -C debuginfo=0 -C codegen-units=1 $(EXTRA_FLAGS)

build:
	rustc src/main.rs --crate-type bin --edition 2021 -o $(OUTPUT_FOLDER)/dupe_finder.$(EXT) $(FLAGS)
