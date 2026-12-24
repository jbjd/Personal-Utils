import argparse
import os
import shutil
from pathlib import Path

import pathspec
from personal_compile_tools.file_operations import walk_folder


class Args(argparse.Namespace):
    source: str
    target: str


def parse_args() -> Args:
    parser = argparse.ArgumentParser(
        "Dir Aligner",
        "Efficiently copies/removes files from target so it aligns with source",
    )
    parser.add_argument(
        "source",
        help="Source dir to copy from.",
    )
    parser.add_argument(
        "target",
        help="Terget dir to copy files from source / remove files not in source",
    )

    return parser.parse_args()  # ty: ignore[invalid-explicit-return]


args: Args = parse_args()

source: str = os.path.realpath(args.source)
target: str = os.path.realpath(args.target)

assert os.path.isdir(source), "Source is not a readable dir"
assert os.path.isdir(target), "Target is not a readable dir"

try:
    common_path: str = os.path.commonpath([source, target])
    assert common_path != source, "Source is the same as or a sub dir of Target"
    assert common_path != target, "Target is a sub dir of Source"
except ValueError:
    # Paths are on different drives which is OK
    pass

input(
    f"Will align from source\n---\n{source}\n---\nInto"
    f" target\n---\n{target}\n---\nPress Enter to confirm..."
)

print("\nStaring\n")

ignore_dirs = ["$RECYCLE.BIN", "System Volume Information", ".git", "__pycache__"]


def _is_gitignored(
    entry_path: str,
    is_dir: bool,
    specs: list[tuple[str, pathspec.PathSpec]],
) -> bool:
    for base_dir, spec in specs:
        rel_path = Path(entry_path).relative_to(base_dir).as_posix()
        if is_dir:
            rel_path += "/"
        if spec.match_file(rel_path):
            return True
    return False


def _get_dir_size_and_file_count(dir_path: str) -> tuple[int, int]:
    byte_size: int = 0
    file_count: int = 0
    for file in walk_folder(dir_path, folders_to_ignore=ignore_dirs):
        file_count += 1
        byte_size += os.stat(file).st_size

    return (byte_size, file_count)


# Optimization, count source data while copying
source_byte_size: int = 0
source_file_count: int = 0


def copy_new_files(
    source: str,
    target: str,
    specs: list[tuple[str, pathspec.PathSpec]] | None = None,
):
    global source_byte_size, source_file_count

    if specs is None:
        specs = []

    gitignore_path = os.path.join(source, ".gitignore")
    if os.path.isfile(gitignore_path):
        with open(gitignore_path, "r", encoding="utf-8", errors="ignore") as f:
            new_spec = pathspec.PathSpec.from_lines("gitwildmatch", f)
        specs = [*specs, (source, new_spec)]

    source_files: set[str] = set()
    source_dirs: set[str] = set()

    with os.scandir(source) as it:
        for entry in it:
            basename = entry.name
            is_dir = entry.is_dir(follow_symlinks=False)
            if is_dir and basename in ignore_dirs:
                print("- Always skipped:", basename)
                continue
            if _is_gitignored(entry.path, is_dir, specs):
                print("- This item matched git ignore:", basename)
                continue
            if is_dir:
                source_dirs.add(basename)
            else:
                source_files.add(basename)

    target_files: set[str] = set()
    target_dirs: set[str] = set()
    with os.scandir(target) as it:
        for entry in it:
            basename = entry.name
            if entry.is_dir(follow_symlinks=False):
                if basename not in ignore_dirs:
                    target_dirs.add(basename)
            else:
                target_files.add(basename)

    to_add = set()

    # TODO: Metadata is known during scandir, can collect it there to save time
    source_file_count += len(source_files)
    for file in source_files:
        source_file: str = os.path.join(source, file)
        source_stat = os.stat(source_file)
        source_byte_size += source_stat.st_size

        if file not in target_files:
            to_add.add(file)
            continue

        target_file: str = os.path.join(target, file)
        target_stat = os.stat(target_file)
        if (
            source_stat.st_mtime > target_stat.st_mtime
            or source_stat.st_size != target_stat.st_size
        ):
            to_add.add(file)

    to_remove = target_files.difference(source_files)

    new_dirs = source_dirs.difference(target_dirs)
    deletable_dirs = target_dirs.difference(source_dirs)

    if to_remove:
        print("Files to Remove: ", len(to_remove))

    for file in to_remove:
        os.remove(os.path.join(target, file))

    if deletable_dirs:
        print("Folders to Remove: ", len(deletable_dirs))

    for dir_name in deletable_dirs:
        shutil.rmtree(os.path.join(target, dir_name))

    if to_add:
        print("Files to Add/Update: ", len(to_add))

    for file in to_add:
        old_file = os.path.join(source, file)
        new_file = os.path.join(target, file)
        with open(old_file, "rb") as fp:
            s = fp.read()
        with open(new_file, "wb") as fp:
            fp.write(s)

    if new_dirs:
        print("Folders to Add: ", len(new_dirs))

    for dir_name in new_dirs:
        os.makedirs(os.path.join(target, dir_name), exist_ok=True)

    for dir_name in source_dirs:
        print(f"=====\nRecursing into {dir_name}")
        old_folder = os.path.join(source, dir_name)
        new_folder = os.path.join(target, dir_name)
        copy_new_files(old_folder, new_folder, specs)


if __name__ == "__main__":
    copy_new_files(source, target)

    print("\n=====\nVerifying sizes...")

    print(f"Source size now: {source_byte_size:,} with {source_file_count:,} files")

    target_byte_size, target_file_count = _get_dir_size_and_file_count(target)
    print(f"Target size now: {target_byte_size:,} with {target_file_count:,} files")
