import time
from settings import config, create_matrix
from display import TrainBoardDisplay
from cta_api import CtaApi  # Replace with your actual module name


def main():
    matrix = create_matrix()
    display = TrainBoardDisplay(matrix, config)
    cta = CtaApi()  # Or call CtaApi.fetch_train_times directly if it's a @staticmethod/@classmethod

    station_id = "12345"  # Or config["cta"]["map_id"]
    poll_interval = 30

    try:
        while True:
            try:
                arrivals = CtaApi.fetch_train_times()
                display.render(arrivals)
            except Exception as err:
                print(f"Error fetching CTA data: {err}")

            time.sleep(poll_interval)

    except KeyboardInterrupt:
        print("\nShutting down display...")
        matrix.Clear()


if __name__ == "__main__":
    main()

