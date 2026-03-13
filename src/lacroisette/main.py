"""CLI entrypoint for local bootstrap."""

from __future__ import annotations

import json

from lacroisette.api.health import healthcheck
from lacroisette.core.config import load_config
from lacroisette.core.logger import get_logger


def main() -> None:
    """Start minimal runtime and emit healthcheck payload."""

    config = load_config()
    logger = get_logger("lacroisette.bootstrap", config.log_level)
    logger.info("bootstrap_started")
    print(json.dumps(healthcheck(config), sort_keys=True))


if __name__ == "__main__":
    main()
