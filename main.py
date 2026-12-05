import os
import struct
import zlib

"""Generates a newspaper-style front-page PNG for the make.fun
news-image-20261205 bounty entry. The PNG is produced with a hand-rolled
encoder (zlib-compressed IDAT chunks assembled manually via struct/zlib,
no imaging library), and the layout code renders headlines, columns, and
rules using a built-in 5x7 pixel bitmap font to look like a print newspaper.
"""

# ---------------------------------------------------------------------------
# Canvas / output configuration
# ---------------------------------------------------------------------------
WIDTH = 1024
HEIGHT = 1024
MARGIN = 20
CONTENT_X0 = MARGIN
CONTENT_W = WIDTH - 2 * MARGIN  # 984

BG = (251, 247, 235)       # cream/light background
BLACK = (18, 30, 42)       # dark navy/black text
WHITE = (255, 255, 255)
BLUE = (38, 71, 159)
RED = (213, 58, 64)
GREEN = (28, 145, 84)
ORANGE = (255, 142, 41)
DARKGRAY = (75, 75, 98)
LIGHTGRAY = (211, 207, 194)

MAKEFUN_OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_PATH = os.path.join(MAKEFUN_OUTPUT_DIR, "entry.png")

# ---------------------------------------------------------------------------
# 5x5 pixel font. Supported: A-Z 0-9 space . , ' - : $ % / ! ( ) & +
# ---------------------------------------------------------------------------
_FONT_5x7 = {
    'A': [0,1,1,1,0, 1,0,0,0,1, 1,1,1,1,1, 1,0,0,0,1, 1,0,0,0,1],
    'B': [1,1,1,1,0, 1,0,0,0,1, 1,1,1,1,0, 1,0,0,0,1, 1,1,1,1,0],
    'C': [0,1,1,1,1, 1,0,0,0,0, 1,0,0,0,0, 1,0,0,0,0, 0,1,1,1,1],
    'D': [1,1,1,0,0, 1,0,0,1,0, 1,0,0,0,1, 1,0,0,1,0, 1,1,1,0,0],
    'E': [1,1,1,1,1, 1,0,0,0,0, 1,1,1,1,0, 1,0,0,0,0, 1,1,1,1,1],
    'F': [1,1,1,1,1, 1,0,0,0,0, 1,1,1,1,0, 1,0,0,0,0, 1,0,0,0,0],
    'G': [0,1,1,1,1, 1,0,0,0,0, 1,0,1,1,1, 1,0,0,0,1, 0,1,1,1,1],
    'H': [1,0,0,0,1, 1,0,0,0,1, 1,1,1,1,1, 1,0,0,0,1, 1,0,0,0,1],
    'I': [1,1,1,1,1, 0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0, 1,1,1,1,1],
    'J': [0,0,0,0,1, 0,0,0,0,1, 0,0,0,0,1, 1,0,0,0,1, 0,1,1,1,0],
    'K': [1,0,0,0,1, 1,0,0,1,0, 1,1,1,0,0, 1,0,0,1,0, 1,0,0,0,1],
    'L': [1,0,0,0,0, 1,0,0,0,0, 1,0,0,0,0, 1,0,0,0,0, 1,1,1,1,1],
    'M': [1,0,0,0,1, 1,1,0,1,1, 1,0,1,0,1, 1,0,0,0,1, 1,0,0,0,1],
    'N': [1,0,0,0,1, 1,1,0,0,1, 1,0,1,0,1, 1,0,0,1,1, 1,0,0,0,1],
    'O': [0,1,1,1,0, 1,0,0,0,1, 1,0,0,0,1, 1,0,0,0,1, 0,1,1,1,0],
    'P': [1,1,1,1,0, 1,0,0,0,1, 1,1,1,1,0, 1,0,0,0,0, 1,0,0,0,0],
    'Q': [0,1,1,1,0, 1,0,0,0,1, 1,0,0,0,1, 1,0,0,1,0, 0,1,1,0,1],
    'R': [1,1,1,1,0, 1,0,0,0,1, 1,1,1,1,0, 1,0,1,0,0, 1,0,0,1,0],
    'S': [0,1,1,1,1, 1,0,0,0,0, 0,1,1,1,0, 0,0,0,0,1, 1,1,1,1,0],
    'T': [1,1,1,1,1, 0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0],
    'U': [1,0,0,0,1, 1,0,0,0,1, 1,0,0,0,1, 1,0,0,0,1, 0,1,1,1,0],
    'V': [1,0,0,0,1, 1,0,0,0,1, 1,0,0,0,1, 0,1,1,1,0, 0,0,1,0,0],
    'W': [1,0,0,0,1, 1,0,0,0,1, 1,0,1,0,1, 1,1,0,1,1, 1,0,0,0,1],
    'X': [1,0,0,0,1, 0,1,1,1,0, 0,0,1,0,0, 0,1,1,1,0, 1,0,0,0,1],
    'Y': [1,0,0,0,1, 0,1,1,1,0, 0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0],
    'Z': [1,1,1,1,1, 0,0,0,1,0, 0,0,1,0,0, 0,1,0,0,0, 1,1,1,1,1],
    '0': [0,1,1,1,0, 1,0,0,1,1, 1,0,1,0,1, 1,1,0,0,1, 0,1,1,1,0],
    '1': [0,0,1,0,0, 0,1,1,0,0, 1,0,1,0,0, 0,0,1,0,0, 1,1,1,1,1],
    '2': [0,1,1,1,0, 1,0,0,0,1, 0,0,0,1,0, 0,0,1,0,0, 1,1,1,1,1],
    '3': [1,1,1,1,0, 0,0,0,0,1, 0,1,1,1,0, 0,0,0,0,1, 1,1,1,1,0],
    '4': [1,0,0,1,0, 1,0,0,1,0, 1,1,1,1,1, 0,0,0,1,0, 0,0,0,1,0],
    '5': [1,1,1,1,1, 1,0,0,0,0, 1,1,1,1,0, 0,0,0,0,1, 1,1,1,1,0],
    '6': [0,1,1,1,0, 1,0,0,0,0, 1,1,1,1,0, 1,0,0,0,1, 0,1,1,1,0],
    '7': [1,1,1,1,1, 0,0,0,1,0, 0,0,1,0,0, 0,1,0,0,0, 1,0,0,0,0],
    '8': [0,1,1,1,0, 1,0,0,0,1, 0,1,1,1,0, 1,0,0,0,1, 0,1,1,1,0],
    '9': [0,1,1,1,0, 1,0,0,0,1, 0,1,1,1,1, 0,0,0,0,1, 0,1,1,1,0],
    ' ': [0,0,0,0,0]*5,
    '.': [0]*20 + [0,0,1,0,0],
    ',': [0]*15 + [0,0,0,1,0, 0,0,1,0,0],
    '\'': [0,0,1,0,0, 0,0,1,0,0, 0,0,0,0,0, 0,0,0,0,0, 0,0,0,0,0],
    '-': [0,0,0,0,0, 0,0,0,0,0, 1,1,1,1,1, 0,0,0,0,0, 0,0,0,0,0],
    ':': [0,0,0,0,0, 0,1,0,0,0, 0,0,0,0,0, 0,1,0,0,0, 0,0,0,0,0],
    '$': [0,1,1,1,0, 1,0,1,0,0, 0,1,1,1,0, 0,0,1,0,1, 0,1,1,1,0],
    '%': [1,0,0,0,1, 0,0,0,1,0, 0,0,1,0,0, 0,1,0,0,0, 1,0,0,0,1],
    '/': [0,0,0,0,1, 0,0,0,1,0, 0,0,1,0,0, 0,1,0,0,0, 1,0,0,0,0],
    '!': [0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0, 0,0,0,0,0, 0,0,1,0,0],
    '(': [0,0,0,1,0, 0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0, 0,0,0,1,0],
    ')': [0,1,0,0,0, 0,0,1,0,0, 0,0,1,0,0, 0,0,1,0,0, 0,1,0,0,0],
    '&': [0,1,1,0,0, 1,0,0,1,0, 0,1,1,0,0, 1,0,0,1,0, 0,1,1,0,1],
    '+': [0,0,1,0,0, 0,0,1,0,0, 1,1,1,1,1, 0,0,1,0,0, 0,0,1,0,0],
}

FONT_W = 5
FONT_H = 5

# Scale-multiplier for different font sizes (named reference points).
_FONT_SCALES = {
    'masthead': 6,
    'headline': 3,
    'body': 2,
    'tiny': 1,
}

# ---------------------------------------------------------------------------
# Low-level canvas drawing
# ---------------------------------------------------------------------------

def new_canvas():
    return bytearray(bytes(BG) * (WIDTH * HEIGHT))


def fill_rect(buf, x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(x, 0)
    y0 = max(y, 0)
    x1 = min(x + w, WIDTH)
    y1 = min(y + h, HEIGHT)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    stride = WIDTH * 3
    row_len = len(row)
    for yy in range(y0, y1):
        off = yy * stride + x0 * 3
        buf[off:off + row_len] = row


def draw_char(buf, x, y, ch, scale, color):
    glyph = _FONT_5x7.get(ch.upper())
    if glyph is None:
        return
    for row in range(FONT_H):
        base = row * FONT_W
        for col in range(FONT_W):
            if glyph[base + col]:
                fill_rect(buf, x + col * scale, y + row * scale, scale, scale, color)


def draw_text(buf, x, y, text, scale, color):
    cx = x
    advance = (FONT_W + 1) * scale
    for ch in text:
        draw_char(buf, cx, y, ch, scale, color)
        cx += advance
    return cx - x


def text_width(text, scale):
    return len(text) * (FONT_W + 1) * scale


def char_capacity(width_px, scale):
    """Max characters that fit within width_px at the given scale."""
    return max(1, width_px // ((FONT_W + 1) * scale))


def _check_fits(text, max_chars):
    if len(text) > max_chars:
        raise ValueError(
            "TEXT DOES NOT FIT: %d chars > %d allowed: %r" % (len(text), max_chars, text)
        )
    return True


def wrap_text(text, max_chars):
    """Greedy word-wrap. Never breaks a word unless it alone exceeds max_chars."""
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        while len(word) > max_chars:
            if cur:
                lines.append(cur)
                cur = ''
            lines.append(word[:max_chars])
            word = word[max_chars:]
        candidate = (cur + ' ' + word).strip() if cur else word
        if len(candidate) <= max_chars:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines:
        _check_fits(line, max_chars)
    return lines


# ---------------------------------------------------------------------------
# PNG encoder (stdlib only: struct for chunk framing, zlib for IDAT + crc32)
# ---------------------------------------------------------------------------

def _png_chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def write_png(path, width, height, buf):
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0 (None) for every scanline
        raw.extend(buf[y * stride:(y + 1) * stride])
    compressed = zlib.compress(bytes(raw), 9)

    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit RGB truecolor
    png = (
        sig
        + _png_chunk(b'IHDR', ihdr)
        + _png_chunk(b'IDAT', compressed)
        + _png_chunk(b'IEND', b'')
    )

    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)

    if len(png) > 1024 * 1024:
        raise ValueError("PNG output exceeds 1 MiB: %d bytes" % len(png))
    return len(png)


# ---------------------------------------------------------------------------
# Content: 5 December 2026 front page
# ---------------------------------------------------------------------------

MASTHEAD_TITLE = "WORLD DISPATCH"
MASTHEAD_DATE = "SATURDAY, DECEMBER 5, 2026"

# (number, category tag, headline scale, headline text, body text or None, max lines)
TILES = [
    (1, "EUROPE / SECURITY", 3,
     "RUSSIA THREATENS UK, FRANCE OVER ALLEGED FAKE CALL TRANSCRIPT",
     "LONDON, PARIS DISMISS RECORDING AS A FABRICATION", 2),
    (2, "UKRAINE / WAR", 3,
     "RUSSIAN STRIKES HIT KYIV, GERMAN EMBASSY DAMAGED",
     "AT LEAST 25 KILLED ACROSS UKRAINE IN SINGLE DAY OF ATTACKS", 2),
    (3, "US / NATO", 2,
     "RUBIO TELLS NATO ALLIES RUSSIA ISN'T SERIOUS ABOUT PEACE",
     "BREAKS FROM WHITE HOUSE'S MORE OPTIMISTIC PUBLIC LINE", 2),
    (4, "ASIA / DIPLOMACY", 2,
     "KIM, XI PLEDGE CLOSER TIES AFTER BEIJING STATE VISIT",
     "FIRST TRIP TO CHINA FOR NORTH KOREAN LEADER IN 15 YEARS", 2),
    (5, "US / COURTS", 2,
     "SUPREME COURT SPLIT OVER STATE BANS ON AR-15 STYLE RIFLES",
     None, 1),
    (6, "US / ARCTIC", 2,
     "WHITE HOUSE WEIGHS ARCTIC PUSH ON ALLIES' SPENDING",
     None, 1),
    (7, "UKRAINE / TALKS", 2,
     "WITKOFF, KUSHNER CALL WASHINGTON TALKS PRODUCTIVE",
     None, 1),
    (8, "US / CONGRESS", 2,
     "37 DEMOCRATS, 1 REPUBLICAN WANT WITKOFF REMOVED",
     None, 1),
    (9, "EUROPE / SANCTIONS", 2,
     "MILIBAND PUSHES ALLIES TO HIT RUSSIA'S SHADOW FLEET",
     None, 1),
    (10, "US / POLITICS", 2,
     "TRUMP BLASTS MOVE TO STRIP JOHN WAYNE AIRPORT NAME",
     None, 1),
]

TICKER_ITEMS = [
    "25+ KILLED IN RUSSIAN STRIKES ACROSS UKRAINE",
    "15 YEARS SINCE KIM'S LAST CHINA VISIT",
    "37 LAWMAKERS DEMAND WITKOFF'S REMOVAL",
]

ALSO_TODAY_TITLE = "ALSO TODAY"

ALSO_TODAY_COLUMNS = [
    [
        ("EUROPE", [
            "GERMANY SUMMONS RUSSIAN ENVOY OVER KYIV STRIKE",
            "RUSSIA WARNS POLAND AGAINST DOWNING MISSILES",
            "NATO FOREIGN MINISTERS MEET IN BRUSSELS ON WAR FEARS",
            "MOSCOW SAYS HOLDOUTS NEED NOT JOIN PEACE TALKS",
            "MILIBAND PRESSES ALLIES ON RUSSIA'S SHADOW FLEET",
            "EU WEIGHS NEW CURBS ON SANCTIONS-EVADING TANKERS",
        ]),
    ],
    [
        ("AMERICAS", [
            "THUNE FILES CLOTURE ON UKRAINE SUPPORT ACT",
            "SENATE UKRAINE AID VOTE SET FOR DECEMBER 7",
            "DEMOCRATS' LETTER CITES WITKOFF DEFERENCE TO MOSCOW",
            "WHITE HOUSE DEFENDS ENVOY'S NEGOTIATING ROLE",
        ]),
        ("MIDDLE EAST", [
            "UN REPORT FINDS ISRAEL WAR CRIMES IN LEBANON",
            "LEBANON PROBE INTO WAR CRIMES FINDINGS CONTINUES",
            "GAZA HUMANITARIAN CRISIS DEEPENS IN WINTER STORMS",
            "AID GROUPS WARN OF FUEL SHORTAGES IN GAZA SHELTERS",
        ]),
    ],
    [
        ("ASIA/OTHER", [
            "INDIA, US HOLD TRADE TALKS IN NEW DELHI",
            "RBI POLICY DECISION LOOMS THIS WEEK",
            "GUKESH CONTINUES WORLD CHESS TITLE DEFENSE",
            "NEW EBOLA VACCINE TRIAL BEGINS IN CONGO",
            "CONGO EBOLA OUTBREAK DEATH TOLL PASSES 6,000",
            "KIM, XI PLEDGE CLOSER TIES AFTER BEIJING VISIT",
        ]),
    ],
]

FOOTER_LINE_1 = "WORLD DISPATCH STAFF & WIRE REPORTS - NO ENDORSEMENT IMPLIED"
FOOTER_LINE_2 = "SATURDAY EDITION - DECEMBER 5, 2026 - VOL 1, NO 1"

# ---------------------------------------------------------------------------
# Section heights (measured analytically so layout can be balanced before
# anything is drawn) and the matching draw functions.
# ---------------------------------------------------------------------------

TAG_SCALE = 1
TAG_PAD = 5
TAG_GAP_AFTER = 5
LINE_GAP = 3
BODY_GAP_AFTER = 5
RULE_GAP_AFTER = 9


def category_color(tag):
    head = tag.upper()
    if 'EUROPE' in head:
        return BLUE
    if 'UKRAINE' in head:
        return ORANGE
    if 'ASIA' in head:
        return GREEN
    if 'US' in head:
        return RED
    return DARKGRAY


def measure_masthead():
    title_h = FONT_H * _FONT_SCALES['masthead']
    date_h = FONT_H * 2
    return title_h + 6 + date_h + 6 + 2  # title, gap, date, gap, rule


def draw_masthead(buf, y0):
    _check_fits(MASTHEAD_TITLE, char_capacity(CONTENT_W, _FONT_SCALES['masthead']))
    tw = text_width(MASTHEAD_TITLE, _FONT_SCALES['masthead'])
    draw_text(buf, (WIDTH - tw) // 2, y0, MASTHEAD_TITLE, _FONT_SCALES['masthead'], BLACK)
    y = y0 + FONT_H * _FONT_SCALES['masthead'] + 6

    _check_fits(MASTHEAD_DATE, char_capacity(CONTENT_W, 2))
    dw = text_width(MASTHEAD_DATE, 2)
    draw_text(buf, (WIDTH - dw) // 2, y, MASTHEAD_DATE, 2, DARKGRAY)
    y += FONT_H * 2 + 6

    fill_rect(buf, CONTENT_X0, y, CONTENT_W, 2, BLACK)
    y += 2
    return y


def measure_tile(headline_text, headline_scale, body_text, max_lines):
    maxc = char_capacity(CONTENT_W, headline_scale)
    lines = wrap_text(headline_text, maxc)
    if len(lines) > max_lines:
        raise ValueError("headline too long (%d lines > %d): %r" % (len(lines), max_lines, headline_text))
    h = FONT_H * TAG_SCALE + TAG_PAD * 2 + TAG_GAP_AFTER
    h += len(lines) * (FONT_H * headline_scale + LINE_GAP)
    if body_text:
        h += FONT_H * 1 + BODY_GAP_AFTER
    h += 1 + RULE_GAP_AFTER
    return h, lines


def draw_tile(buf, y, number, category, headline_text, headline_scale, body_text, max_lines):
    _, lines = measure_tile(headline_text, headline_scale, body_text, max_lines)
    color = category_color(category)

    tag = "%02d / %s" % (number, category)
    tag_maxc = char_capacity(CONTENT_W, TAG_SCALE)
    _check_fits(tag, tag_maxc)
    tag_w = text_width(tag, TAG_SCALE) + TAG_PAD * 2
    tag_h = FONT_H * TAG_SCALE + TAG_PAD * 2
    fill_rect(buf, CONTENT_X0, y, tag_w, tag_h, color)
    draw_text(buf, CONTENT_X0 + TAG_PAD, y + TAG_PAD, tag, TAG_SCALE, WHITE)
    y += tag_h + TAG_GAP_AFTER

    hmaxc = char_capacity(CONTENT_W, headline_scale)
    for line in lines:
        _check_fits(line, hmaxc)
        draw_text(buf, CONTENT_X0, y, line, headline_scale, BLACK)
        y += FONT_H * headline_scale + LINE_GAP

    if body_text:
        bmaxc = char_capacity(CONTENT_W, 1)
        _check_fits(body_text, bmaxc)
        draw_text(buf, CONTENT_X0, y, body_text, 1, DARKGRAY)
        y += FONT_H * 1 + BODY_GAP_AFTER

    fill_rect(buf, CONTENT_X0, y, CONTENT_W, 1, LIGHTGRAY)
    y += 1 + RULE_GAP_AFTER
    return y


def measure_headline_tier():
    total = 0
    for number, category, hscale, headline, body, max_lines in TILES:
        h, _ = measure_tile(headline, hscale, body, max_lines)
        total += h
    return total


def draw_headline_tier(buf, y):
    for number, category, hscale, headline, body, max_lines in TILES:
        y = draw_tile(buf, y, number, category, headline, hscale, body, max_lines)
    return y


TICKER_SCALE = 1
TICKER_BAND_H = 36
TICKER_BULLET = 6
TICKER_GAP = 14


def measure_ticker():
    return TICKER_BAND_H


def draw_ticker(buf, y0):
    maxc = char_capacity(CONTENT_W, TICKER_SCALE)
    for item in TICKER_ITEMS:
        _check_fits(item, maxc)

    fill_rect(buf, 0, y0, WIDTH, TICKER_BAND_H, BLACK)

    widths = [text_width(item, TICKER_SCALE) for item in TICKER_ITEMS]
    sep_w = TICKER_GAP * 2 + TICKER_BULLET
    total_w = sum(widths) + sep_w * (len(TICKER_ITEMS) - 1)
    if total_w > CONTENT_W:
        raise ValueError("ticker content too wide: %d > %d" % (total_w, CONTENT_W))

    x = (WIDTH - total_w) // 2
    text_y = y0 + (TICKER_BAND_H - FONT_H * TICKER_SCALE) // 2
    bullet_y = y0 + TICKER_BAND_H // 2 - TICKER_BULLET // 2
    for i, item in enumerate(TICKER_ITEMS):
        draw_text(buf, x, text_y, item, TICKER_SCALE, WHITE)
        x += widths[i]
        if i != len(TICKER_ITEMS) - 1:
            x += TICKER_GAP
            fill_rect(buf, x, bullet_y, TICKER_BULLET, TICKER_BULLET, ORANGE)
            x += TICKER_BULLET + TICKER_GAP
    return y0 + TICKER_BAND_H


ALSO_TODAY_TITLE_SCALE = 3
ALSO_TODAY_HEADER_SCALE = 2
ALSO_TODAY_ITEM_SCALE = 1
ALSO_TODAY_COL_GAP = 24
ALSO_TODAY_ROW_GAP = 5
ALSO_TODAY_GROUP_GAP = 8

N_COLS = 3
COL_W = (CONTENT_W - ALSO_TODAY_COL_GAP * (N_COLS - 1)) // N_COLS
COL_X = [CONTENT_X0 + i * (COL_W + ALSO_TODAY_COL_GAP) for i in range(N_COLS)]


def measure_also_today_column(groups):
    h = 0
    for header, items in groups:
        h += FONT_H * ALSO_TODAY_HEADER_SCALE + 3
        h += 1 + 4
        h += len(items) * (FONT_H * ALSO_TODAY_ITEM_SCALE + ALSO_TODAY_ROW_GAP)
        h += ALSO_TODAY_GROUP_GAP
    return h


def measure_also_today():
    title_h = FONT_H * ALSO_TODAY_TITLE_SCALE + 6 + 2 + 10
    col_h = max(measure_also_today_column(g) for g in ALSO_TODAY_COLUMNS)
    return title_h + col_h


def draw_also_today(buf, y0):
    _check_fits(ALSO_TODAY_TITLE, char_capacity(CONTENT_W, ALSO_TODAY_TITLE_SCALE))
    draw_text(buf, CONTENT_X0, y0, ALSO_TODAY_TITLE, ALSO_TODAY_TITLE_SCALE, BLACK)
    y = y0 + FONT_H * ALSO_TODAY_TITLE_SCALE + 6
    fill_rect(buf, CONTENT_X0, y, CONTENT_W, 2, BLACK)
    y += 2 + 10
    top_y = y

    header_maxc = char_capacity(COL_W, ALSO_TODAY_HEADER_SCALE)
    item_maxc = char_capacity(COL_W, ALSO_TODAY_ITEM_SCALE)

    max_bottom = top_y
    for ci, groups in enumerate(ALSO_TODAY_COLUMNS):
        cy = top_y
        cx = COL_X[ci]
        for header, items in groups:
            _check_fits(header, header_maxc)
            draw_text(buf, cx, cy, header, ALSO_TODAY_HEADER_SCALE, BLUE)
            cy += FONT_H * ALSO_TODAY_HEADER_SCALE + 3
            fill_rect(buf, cx, cy, COL_W, 1, LIGHTGRAY)
            cy += 1 + 4
            for item in items:
                _check_fits(item, item_maxc)
                draw_text(buf, cx, cy, item, ALSO_TODAY_ITEM_SCALE, BLACK)
                cy += FONT_H * ALSO_TODAY_ITEM_SCALE + ALSO_TODAY_ROW_GAP
            cy += ALSO_TODAY_GROUP_GAP
        max_bottom = max(max_bottom, cy)
    return max_bottom


def measure_footer():
    return (FONT_H * 1 + 4) * 2


def draw_footer(buf, y0):
    maxc = char_capacity(CONTENT_W, 1)
    _check_fits(FOOTER_LINE_1, maxc)
    _check_fits(FOOTER_LINE_2, maxc)
    w1 = text_width(FOOTER_LINE_1, 1)
    w2 = text_width(FOOTER_LINE_2, 1)
    draw_text(buf, (WIDTH - w1) // 2, y0, FOOTER_LINE_1, 1, DARKGRAY)
    draw_text(buf, (WIDTH - w2) // 2, y0 + FONT_H + 4, FOOTER_LINE_2, 1, DARKGRAY)
    return y0 + measure_footer()


# ---------------------------------------------------------------------------
# Full page layout
# ---------------------------------------------------------------------------

def build_image():
    section_heights = [
        measure_masthead(),
        measure_headline_tier(),
        measure_ticker(),
        measure_also_today(),
        measure_footer(),
    ]
    content_total = sum(section_heights)
    n_gaps = len(section_heights) + 1  # top margin + between each pair + bottom margin
    leftover = HEIGHT - content_total
    if leftover < n_gaps * 4:
        raise ValueError("content too tall to fit canvas: %d needed, %d available" % (content_total, HEIGHT))
    gap = leftover // n_gaps

    buf = new_canvas()
    y = gap
    y = draw_masthead(buf, y)
    y += gap
    y = draw_headline_tier(buf, y)
    y += gap
    y = draw_ticker(buf, y)
    y += gap
    y = draw_also_today(buf, y)
    y += gap
    y = draw_footer(buf, y)

    return buf


def main():
    buf = build_image()
    size = write_png(OUTPUT_PATH, WIDTH, HEIGHT, buf)
    print("Wrote %s (%d bytes)" % (OUTPUT_PATH, size))


if __name__ == "__main__":
    main()
