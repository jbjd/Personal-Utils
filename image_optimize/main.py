if __name__ == "__main__":
    from src.args import Args, parse_args
    from src.log import get_logger, logging_setup

    args: Args = parse_args()

    logging_setup(args.verbose)
    _logger = get_logger()

    from src.optimize import optimize_dir

    count, saved_bytes = optimize_dir(args.path, args.pattern, args.recursive)

    _logger.warning("--- Results ---")
    _logger.warning(f"Found {count} images")
    _logger.warning(f"Saved {saved_bytes:,} bytes")
