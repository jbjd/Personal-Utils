import argparse
import os
import shutil
from pathlib import Path

import pathspec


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

    return parser.parse_args()  # type: ignore[return-value]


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


def get_non_ignored_size(
    root_dir: str,
    specs: list[tuple[str, pathspec.PathSpec]] | None = None,
) -> tuple[int, int]:
    if specs is None:
        specs = []

    gitignore_path = os.path.join(root_dir, ".gitignore")
    if os.path.isfile(gitignore_path):
        with open(gitignore_path, "r", encoding="utf-8", errors="ignore") as f:
            new_spec = pathspec.PathSpec.from_lines("gitwildmatch", f)
        specs = [*specs, (root_dir, new_spec)]

    total_bytes = 0
    file_count = 0

    with os.scandir(root_dir) as it:
        for entry in it:
            basename = entry.name
            is_dir = entry.is_dir(follow_symlinks=False)

            if is_dir and basename in ignore_dirs:
                continue
            if _is_gitignored(entry.path, is_dir, specs):
                continue

            if is_dir:
                sub_bytes, sub_files = get_non_ignored_size(entry.path, specs)
                total_bytes += sub_bytes
                file_count += sub_files
            else:
                total_bytes += entry.stat(follow_symlinks=False).st_size
                file_count += 1

    return total_bytes, file_count


def copy_new_files(
    source: str,
    target: str,
    specs: list[tuple[str, pathspec.PathSpec]] | None = None,
):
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
                print("Folders of this name are always skipped:", basename)
                continue
            if _is_gitignored(entry.path, is_dir, specs):
                print("This item matched git ignore:", basename)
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
                    print("Skipping", basename)
            else:
                target_files.add(basename)

    to_add = {
        file
        for file in source_files
        if file not in target_files
        or os.stat(os.path.join(source, file)).st_mtime
        > os.stat(os.path.join(target, file)).st_mtime
        or os.stat(os.path.join(source, file)).st_size
        != os.stat(os.path.join(target, file)).st_size
    }
    to_remove = target_files.difference(source_files)

    new_dirs = source_dirs.difference(target_dirs)
    deletable_dirs = target_dirs.difference(source_dirs)

    has_work: bool = (
        len(to_remove) + len(deletable_dirs) + len(to_add) + len(new_dirs)
    ) > 0

    if has_work:
        print("Files to Remove: ", len(to_remove))

    for file in to_remove:
        os.remove(os.path.join(target, file))

    if has_work:
        print("Folders to Remove: ", len(deletable_dirs))

    for dir_name in deletable_dirs:
        shutil.rmtree(os.path.join(target, dir_name))

    if has_work:
        print("Files to Add/Update: ", len(to_add))

    for file in to_add:
        old_file = os.path.join(source, file)
        new_file = os.path.join(target, file)
        with open(old_file, "rb") as fp:
            s = fp.read()
        with open(new_file, "wb") as fp:
            fp.write(s)

    if has_work:
        print("Folders to Add: ", len(new_dirs))

    for dir_name in new_dirs:
        os.makedirs(os.path.join(target, dir_name), exist_ok=True)

    for dir_name in source_dirs:
        print("=====================================")
        print(f"Recursing into {dir_name}")
        old_folder = os.path.join(source, dir_name)
        new_folder = os.path.join(target, dir_name)
        copy_new_files(old_folder, new_folder, specs)


if __name__ == "__main__":
    copy_new_files(source, target)

    print("\n=====================================")
    print("Verifying non-ignored file sizes...")
    source_bytes, source_files = get_non_ignored_size(source)
    target_bytes, target_files = get_non_ignored_size(target)

    print(f"Source size now: {source_bytes:,} with {source_files:,} files")
    print(f"Target size now: {target_bytes:,} with {target_files:,} files")
