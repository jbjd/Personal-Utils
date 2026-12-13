import argparse
import glob
import os
import shutil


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
    f"Will align from source\n---\n{source}\n---\nInto target\n---\n{target}\n---\nPress Enter to confirm..."
)

print("\nStaring\n")

ignore_dirs = ["$RECYCLE.BIN", "System Volume Information", "__pycache__"]


def copy_new_files(source: str, target: str):
    source_files: set[str] = set()
    source_dirs: set[str] = set()

    for p in glob.glob(os.path.join(source, "*")):
        basename = os.path.basename(p)
        if os.path.isdir(p):
            if basename not in ignore_dirs:
                source_dirs.add(basename)
            else:
                print("Skipping", basename)
        else:
            source_files.add(basename)

    target_files: set[str] = set()
    target_dirs: set[str] = set()
    for p in glob.glob(os.path.join(target, "*")):
        basename = os.path.basename(p)
        if os.path.isdir(p):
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

    has_work = (len(to_remove) + len(deletable_dirs) + len(to_add) + len(new_dirs)) > 0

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
        old_folder = os.path.join(source, dir_name)
        new_folder = os.path.join(target, dir_name)
        shutil.copytree(old_folder, new_folder)

    for dir_name in source_dirs:
        print("=====================================")
        print(f"Recursing into {dir_name}")
        old_folder = os.path.join(source, dir_name)
        new_folder = os.path.join(target, dir_name)
        copy_new_files(old_folder, new_folder)


if __name__ == "__main__":
    copy_new_files(source, target)

    from personal_compile_tools.file_operations import walk_folder

    def get_dir_size(dir_path: str) -> int:
        return sum(
            os.stat(file).st_size
            for file in walk_folder(dir_path, folders_to_ignore=ignore_dirs)
        )

    print("Source size now:", get_dir_size(source))
    print("Target size now:", get_dir_size(target))
