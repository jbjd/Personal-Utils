import io
import os
from enum import StrEnum

from PIL.Image import Image

from src.log import get_logger

_logger = get_logger()


class OptimizeFailure(StrEnum):
    IS_ANIMTED = "animated files not yet supported"


class OptimizeResult:
    __slots__ = ("error", "saved_bytes")

    def __init__(self, saved_bytes: int = 0, error: OptimizeFailure | None = None):
        self.saved_bytes: int = saved_bytes
        self.error: OptimizeFailure | None = error


def _optimize_mode(image: Image) -> Image:
    """Optimizes a PIL Image by removing useless color channels.

    :param image: PIL Image to optimize
    :returns: New PIL Image with optimized mode or original if already optimal"""

    image.load()

    if _has_useless_alpha_channel(image):
        alphaless_mode = image.mode[:-1]
        _logger.info(
            f"Found useless alpha channel, converting {image.mode} to {alphaless_mode}"
        )
        image = image.convert(alphaless_mode)

    if _should_be_grayscale(image):
        gray_mode = "L" + image.mode[3:]
        _logger.info(f"Found RGB image that's all grayscale, converting to {gray_mode}")
        image = image.convert(gray_mode)

    return image


def _has_useless_alpha_channel(image: Image) -> bool:
    """Checks if a PIL Image's alpha channel is all value 255.

    :param image: PIL Image to check
    :returns: If alpha channel is useless"""
    band: int
    match image.mode:
        case "RGBA":
            band = 3
        case "LA":
            band = 1
        case _:
            return False

    return image.im.getband(band).getextrema() == (255, 255)


def _should_be_grayscale(image: Image) -> bool:
    """Checks if a PIL Image only uses grayscale.

    :param image: PIL Image to check
    :returns: If PIL Image should be grayscale"""
    if not image.mode.startswith("RGB"):
        return False

    colors: list[tuple[int, tuple[int, int, int]]] | None = image.im.getcolors(256)
    return colors is not None and all(rgb[0] == rgb[1] == rgb[2] for _, rgb in colors)


def optimize_png(image: Image, file_path: str) -> OptimizeResult:
    if image.format != "PNG":
        raise ValueError

    if getattr(image, "is_animated", False):
        return OptimizeResult(error=OptimizeFailure.IS_ANIMTED)

    image = _optimize_mode(image)

    optimized_bytes = io.BytesIO()
    image.save(
        optimized_bytes,
        "PNG",
        optimize=True,
        icc_profile=image.info.get("icc_profile"),
    )

    buffer: memoryview[int] = optimized_bytes.getbuffer()
    new_size: int = buffer.nbytes
    original_size: int = os.stat(file_path).st_size

    if new_size <= 0 or new_size >= original_size:
        return OptimizeResult()

    with open(file_path, "wb") as fp:
        fp.write(buffer)

    return OptimizeResult(saved_bytes=original_size - new_size)
