import time
from PIL import Image


def gradient_wipe(matrix, canvas, start_img, end_img, wipe_width=16, step=3, delay=0.01):
    """Sweeps a left-to-right gradient transition from start_img to end_img."""
    width, height = matrix.width, matrix.height
    total_travel = width + wipe_width

    start_pixels = start_img.load()

    for edge_x in range(0, total_travel + 1, step):
        frame = end_img.copy()
        pixels = frame.load()

        for x in range(width):
            if x <= edge_x - wipe_width:
                # Fully transitioned to end_img on the left
                factor = 1.0
            elif x < edge_x:
                # Smooth gradient ramp from start_img (0.0) to end_img (1.0)
                factor = 1.0 - ((x - (edge_x - wipe_width)) / wipe_width)
            else:
                # Still start_img on the right
                factor = 0.0

            if factor < 1.0:
                for y in range(height):
                    sr, sg, sb = start_pixels[x, y]
                    if factor == 0.0:
                        pixels[x, y] = (sr, sg, sb)
                    else:
                        er, eg, eb = pixels[x, y]
                        pixels[x, y] = (
                            int(sr + (er - sr) * factor),
                            int(sg + (eg - sg) * factor),
                            int(sb + (eb - sb) * factor),
                        )

        canvas.SetImage(frame)
        canvas = matrix.SwapOnVSync(canvas)
        time.sleep(delay)

    return canvas


def play_startup_sequence(matrix, image_path="cta.ppm", hold_duration: int = 3):
    width, height = matrix.width, matrix.height  # 64 x 32
    canvas = matrix.CreateFrameCanvas()

    # Load and fit cta.ppm to the 64x32 matrix
    logo = Image.open(image_path).convert("RGB")
    if logo.size != (width, height):
        logo = logo.resize((width, height), Image.Resampling.NEAREST)

    black_bg = Image.new("RGB", (width, height), (0, 0, 0))

    # 1. Fast left-to-right gradient wipe from black into cta.ppm (~0.6s)
    canvas = gradient_wipe(matrix, canvas, black_bg, logo)

    # 2. Hold cta.ppm for 3 seconds
    canvas.SetImage(logo)
    canvas = matrix.SwapOnVSync(canvas)
    time.sleep(hold_duration)

    # 3. Fast left-to-right gradient wipe from cta.ppm back to black (~0.6s)
    canvas = gradient_wipe(matrix, canvas, logo, black_bg)

    # Clear BOTH double-buffers to black so cta.ppm never flashes back
    canvas.Clear()
    canvas = matrix.SwapOnVSync(canvas)
    canvas.Clear()
    matrix.SwapOnVSync(canvas)

