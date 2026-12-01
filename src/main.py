import logging
from pathlib import Path
import random
import time
from settings import config, create_matrix
from display import TrainBoardDisplay
from cta_api import CtaApi
from startup import play_startup_sequence


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def next_psa_timestamp(psa_cfg: dict) -> float:
    return time.time() + random.randint(psa_cfg["min_interval"], psa_cfg["max_interval"])


def get_random_psa(directory: str) -> str | None:
    psa_files = list(Path(directory).glob("*.ppm"))
    if not psa_files:
        logging.warning("No .ppm files found in PSA directory: %s", directory)
        return None
    return str(random.choice(psa_files))


def main():
    logging.info("Starting CTA Train Tracker...")
    matrix = create_matrix()
    display = TrainBoardDisplay(matrix, config)

    poll_interval = 30
    psa_cfg = config.get("psa", {})
    next_psa = next_psa_timestamp(psa_cfg) if psa_cfg.get("enabled") else None

    if config["startup"]["enabled"]:
        play_startup_sequence(matrix, image_path="img/cta.ppm", hold_duration=3)

    try:
        while True:
            if next_psa and time.time() >= next_psa:
                psa_image = get_random_psa(psa_cfg.get("directory", "img/psa"))
                if psa_image:
                    logging.info("Playing PSA: %s", psa_image)
                    play_startup_sequence(
                        matrix,
                        image_path=psa_image,
                        hold_duration=psa_cfg.get("duration", 15),
                    )
                next_psa = next_psa_timestamp(psa_cfg)

            try:
                arrivals = CtaApi.fetch_train_times()
                display.render(arrivals)
            except Exception as err:
                logging.error("Error fetching CTA data: %s", err)

            time.sleep(poll_interval)

    except KeyboardInterrupt:
        logging.info("Shutting down display...")
        matrix.Clear()


if __name__ == "__main__":
    main()

