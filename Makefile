ifeq ($(OS),Windows_NT)
	override EXT := .exe
else
	override EXT :=
endif

OPTIMIZATION_LEVEL := 3

EXTRA_C_FLAGS := -march=native -mtune=native -ffinite-math-only -fgcse-las -fgcse-sm -fisolate-erroneous-paths-attribute -fno-signed-zeros -frename-registers -fsched-pressure -s -Wall -Wextra -Werror
override C_FLAGS := -O$(OPTIMIZATION_LEVEL) $(EXTRA_C_FLAGS)

override OUTPUT_FOLDER := commands

EXTRA_RUST_FLAGS := -C target-cpu=native -C embed-bitcode=no -C strip=debuginfo
override RUSTFLAGS := -C opt-level=$(OPTIMIZATION_LEVEL) $(EXTRA_RUST_FLAGS) -C link-arg=/DEBUG:NONE

build-dupe-finder:
	rustc dupe_finder/src/main.rs --crate-type bin --edition 2021 -o commands/dupe_finder$(EXT) $(RUSTFLAGS)

build-hex-to-rgb:
	gcc format_converters/hex_to_rgb.c $(C_FLAGS) -o $(OUTPUT_FOLDER)/hex_to_rgb$(EXT)

build-rgb-to-hex:
	gcc format_converters/rgb_to_hex.c $(C_FLAGS) -o $(OUTPUT_FOLDER)/rgb_to_hex$(EXT)

build-renamer:
	g++ renamer/renamer.cpp $(C_FLAGS) -municode -lshlwapi -o $(OUTPUT_FOLDER)/renamer$(EXT)
