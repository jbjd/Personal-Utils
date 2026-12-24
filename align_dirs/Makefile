ifeq ($(OS),Windows_NT)
	NUITKA_ARGS := --mingw64
else
	NUITKA_ARGS :=
endif

validate:
	ruff check .
	ruff format --check
	ty check .
	codespell .

build:
	python -m nuitka ./main.py --python-flag=no_warnings,static_hashes --deployment --remove-output --output-dir=../commands --output-filename=align_dirs $(NUITKA_ARGS)
