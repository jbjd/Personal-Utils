import argparse


class Args(argparse.Namespace):
    path: str
    pattern: str
    recursive: bool
    verbose: bool


def parse_args() -> Args:
    parser = argparse.ArgumentParser(
        "Image Optimizer",
        "Optimizes PNG image sizes without quality loss",
    )
    parser.add_argument(
        "pattern",
        help="A Unix shell style pattern to detect images. This is case-insensitive.",
    )
    parser.add_argument(
        "-p",
        "--path",
        default="",
        help="Path to check for images. Defaults to current working directory.",
    )
    parser.add_argument("-r", "--recursive", action="store_true")
    parser.add_argument("-v", "--verbose", action="store_true")

    return parser.parse_args()  # ty: ignore[invalid-explicit-return]
