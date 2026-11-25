"""Tests for image optimization."""

import os
from collections.abc import Callable

import pytest
from personal_testing_tools.tmp_file import TmpFile
from PIL import Image

from src.image import optimize_png


@pytest.mark.parametrize(
    ("mode", "expected_mode", "pixel_generator"),
    [
        ("RGB", "RGB", lambda i: (i, i, (i + i) % 200)),
        ("RGBA", "LA", lambda i: (i, i, i, i + 1)),
        ("RGBA", "L", lambda i: (i, i, i, 255)),
        ("LA", "L", lambda i: (i, 255)),
    ],
)
def test_optimize_png(
    mode: str,
    expected_mode: str,
    pixel_generator: Callable[[int], tuple],
):
    """Should saved optimized PNG."""

    with TmpFile() as tmp_file:
        # Setup uncompressed PNG file
        with Image.new(mode, (10, 10)) as image:
            image.putdata([pixel_generator(i) for i in range(100)])
            image.save(tmp_file, "PNG", optimize=False, compress_level=1)
            image.format = "PNG"

            starting_size: int = os.stat(tmp_file).st_size

            optimize_png(image, tmp_file)

        ending_size: int = os.stat(tmp_file).st_size

        assert ending_size > 0
        assert ending_size < starting_size

        with Image.open(tmp_file) as image:
            assert image.mode == expected_mode


def test_optimize_png_validates_format():
    """Should raise if Image.format isn't a PNG."""

    with pytest.raises(ValueError):
        optimize_png(Image.Image(), "")
