import logging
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


def main():
    logging.info("Starting CTA Train Tracker...")
    matrix = create_matrix()
    display = TrainBoardDisplay(matrix, config)
#    cta = CtaApi()  # Or call CtaApi.fetch_train_times directly if it's a @staticmethod/@classmethod

    station_id = "12345"  # Or config["cta"]["map_id"]
    poll_interval = 30


    play_startup_sequence(matrix, image_path="img/cta.ppm")

    try:
        while True:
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

