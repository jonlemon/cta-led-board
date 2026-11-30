from pathlib import Path
from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics  # type: ignore
import tomllib

# Resolves config.toml relative to this file so it works from any working directory
CONFIG_PATH = Path(__file__).parent / "config.toml"

with open(CONFIG_PATH, "rb") as f:
    config = tomllib.load(f)


def create_matrix() -> RGBMatrix:
    options = RGBMatrixOptions()
    for key, value in config["matrix"].items():
        setattr(options, key, value)
    return RGBMatrix(options=options)
