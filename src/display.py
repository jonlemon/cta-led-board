from rgbmatrix import graphics

# CTA Line Colors (R, G, B) — Brown tuned so white text pops on LEDs
ROUTE_COLORS = {
    "Red": (198, 12, 48),
    "Blue": (0, 161, 222),
    "Brn": (125, 62, 24),
    "G": (0, 155, 58),
    "Org": (249, 70, 28),
    "P": (82, 35, 152),
    "Pink": (226, 126, 166),
    "Y": (249, 227, 0),
}


def hex_to_color(hex_val: int) -> graphics.Color:
    return graphics.Color(
        (hex_val >> 16) & 0xFF,
        (hex_val >> 8) & 0xFF,
        hex_val & 0xFF,
    )


class TrainBoardDisplay:
    def __init__(self, matrix, config: dict):
        self.matrix = matrix
        self.canvas = matrix.CreateFrameCanvas()

        self.font = graphics.Font()
        self.font.LoadFont(config["display"]["font"])

        self.char_width = config["display"]["character_width"]
        self.text_color = hex_to_color(config["display"]["text_color"])
        self.header_color = graphics.Color(200, 200, 200)
        self.white = graphics.Color(255, 255, 255)
        self.black = graphics.Color(0, 0, 0)

        # Pull station name from config (trimmed to max chars that fit across 64px)
        max_chars = self.matrix.width // self.char_width
        self.station_name = config["cta"].get("station_name", "")[:max_chars]

        # 4 rows across 32px height: Station Header + 3 arrival rows
        self.header_y = 7
        self.row_y = [15, 23, 31]


    def _get_route_color(self, route: str) -> graphics.Color:
        r, g, b = ROUTE_COLORS.get(route, (80, 80, 80))
        return graphics.Color(r, g, b)

    def _get_row_text_color(self, route: str) -> graphics.Color:
        # Black text on Yellow Line for contrast; white on all other lines
        return self.black if route == "Y" else self.white

    def _fill_row_bg(self, y_baseline: int, bg_color: graphics.Color):
        """Fills the horizontal band behind a train row (leaves 1px top gap between rows)."""
        y_top = y_baseline - 6
        for y in range(y_top, y_baseline + 1):
            graphics.DrawLine(self.canvas, 0, y, self.matrix.width - 1, y, bg_color)

    def _format_time(self, status: str) -> str:
        # Convert "13 min" -> "13m" so it fits cleanly on 64px width
        return status.replace(" min", "m")

    def _draw_right_aligned(self, y: int, color: graphics.Color, text: str):
        width = len(text) * self.char_width
        x = self.matrix.width - width - 1
        graphics.DrawText(self.canvas, self.font, x, y, color, text)

    def _draw_centered_header(self):
        text_width = len(self.station_name) * self.char_width
        x = max(0, (self.matrix.width - text_width) // 2)
        graphics.DrawText(self.canvas, self.font, x, self.header_y, self.header_color, self.station_name)

    def render(self, arrivals: list[dict]):
        self.canvas.Clear()
        self._draw_centered_header()

        if not arrivals:
            graphics.DrawText(self.canvas, self.font, 1, 20, self.text_color, "No arrivals")
            self.canvas = self.matrix.SwapOnVSync(self.canvas)
            return

        for idx, train in enumerate(arrivals[:3]):
            y = self.row_y[idx]
            route = train.get("route", "")
            time_str = self._format_time(train.get("status", ""))

            # Dynamically trim destination so it never collides with right-aligned status
            status_width = len(time_str) * self.char_width
            avail_px = self.matrix.width - status_width - 4  # 1px left pad + 2px gap + 1px right pad
            max_dest_chars = max(1, avail_px // self.char_width)
            dest = train.get("destination", "")[:max_dest_chars]

            # 1. Draw full-width line-colored background band first
            bg_color = self._get_route_color(route)
            row_text_color = self._get_row_text_color(route)
            self._fill_row_bg(y, bg_color)

            # 2. Draw Destination (left-aligned) and Status (right-aligned)
            graphics.DrawText(self.canvas, self.font, 1, y, row_text_color, dest)
            self._draw_right_aligned(y, row_text_color, time_str)

        self.canvas = self.matrix.SwapOnVSync(self.canvas)

