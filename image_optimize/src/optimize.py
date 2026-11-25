import fnmatch
import os

from PIL import Image, UnidentifiedImageError

from src.image import OptimizeResult, optimize_png
from src.log import get_logger

_logger = get_logger()

VALID_FORMATS: tuple[str, ...] = ("PNG",)


def optimize_dir(path: str, pattern: str, recursive: bool) -> tuple[int, int]:
    starting_dir: str = path or os.curdir

    dirs_to_visit: list[str] = [starting_dir]

    count = 0
    saved_bytes = 0

    while dirs_to_visit:
        dir_to_visit: str = dirs_to_visit.pop()

        for inode in os.listdir(dir_to_visit):
            abs_path: str = os.path.join(dir_to_visit, inode)
            if os.path.isdir(abs_path):
                if recursive:
                    dirs_to_visit.append(abs_path)

            elif fnmatch.fnmatch(inode, pattern):
                try:
                    im = Image.open(abs_path)
                except UnidentifiedImageError:
                    _logger.info(f"Found invalid image: {inode}")

                if im.format not in VALID_FORMATS:
                    _logger.warning(f"Found unsupported format {im.format}: {inode}")
                    continue

                _logger.info(f"Optimizing {inode}")
                result: OptimizeResult = optimize_png(im, abs_path)

                count += 1

                if count % 50 == 0:
                    _logger.warning(f"Processed {count} images")

                if result.error is not None:
                    _logger.warning(f"Error processing {inode}: {result.error}")
                else:
                    _logger.info(f"Saved {result.saved_bytes:,} bytes")
                    saved_bytes += result.saved_bytes

    return (count, saved_bytes)
