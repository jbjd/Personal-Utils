import logging


def logging_setup(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.INFO if verbose else logging.WARNING,
        format="%(message)s",
        force=True,
    )


def get_logger() -> logging.Logger:
    logger = logging.getLogger(__name__)

    return logger
