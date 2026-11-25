ifeq ($(OS),Windows_NT)
	override EXT := exe
else
	override EXT := bin
endif

C_FLAGS := -O3 -march=native -mtune=native -ffinite-math-only -fgcse-las -fgcse-sm -fisolate-erroneous-paths-attribute -fno-signed-zeros -frename-registers -fsched-pressure -s -Wall -Wextra -Werror

override OUTPUT_FOLDER := ../commands

build:
	g++ src/renamer.cpp $(C_FLAGS) -municode -lshlwapi -o $(OUTPUT_FOLDER)/renamer.$(EXT)
