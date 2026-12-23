#!/usr/bin/env python3
"""
Generate a high-craft animated Snakes & Ladders GitHub contribution SVG
(Dark + Light themes) using pure Python stdlib.
"""

import argparse
import math
import os
import re
import urllib.request
from datetime import datetime, timedelta

COLS = 10
ROWS = 5
TOTAL_CELLS = COLS * ROWS

CELL_W = 54
CELL_H = 50
GAP = 6
BOARD_X = 24
BOARD_Y = 50

SVG_W = 880
SVG_H = 352

# Ladders: (bottom_tile, top_tile) — placed cleanly with zero clutter
LADDERS = [
    (4, 23),   # Lands on Pranav's real commit week 23
    (13, 34),  # Lands on Pranav's real commit week 34
    (25, 45),  # Lands on Pranav's real commit week 45
]

# Snakes: (head_tile, tail_tile, bend_px)
SNAKES = [
    (39, 20, -34.0),  # Left sweeping S-curve
    (48, 29, 30.0),   # Dramatic right S-curve right before finish!
    (37, 17, -26.0),  # Mid-left graceful curve
]

# Authentic game playthrough (every roll is 1..6; snakes/ladders obeyed)
PLAY_EVENTS = [
    ("roll", 1, 4, 3, "ROLL 3  ·  TILE 04", "neutral"),
    ("ladder", 4, 23, 3, "LADDER  ·  04 → 23", "ladder"),
    ("roll", 23, 25, 2, "ROLL 2  ·  TILE 25", "neutral"),
    ("ladder", 25, 45, 2, "LADDER  ·  25 → 45", "ladder"),
    ("roll", 45, 48, 3, "ROLL 3  ·  TILE 48", "neutral"),
    ("snake", 48, 29, 3, "SNAKE!  ·  48 → 29", "snake"),
    ("roll", 29, 35, 6, "ROLL 6  ·  TILE 35", "neutral"),
    ("roll", 35, 41, 6, "ROLL 6  ·  TILE 41", "neutral"),
    ("roll", 41, 46, 5, "ROLL 5  ·  TILE 46", "neutral"),
    ("roll", 46, 50, 4, "DEPLOYED · 50 / 50", "win"),
]

THEMES = {
    "dark": {
        "bg_a": "#0b101b",
        "bg_b": "#111827",
        "border": "#263044",
        "glow_a": "rgba(56,189,248,0.14)",
        "glow_b": "rgba(167,139,250,0.13)",
        "glow_win": "rgba(251,191,36,0.20)",
        "panel_bg": "#111827",
        "panel_border": "#243047",
        "kpi_bg": "#0b101b",
        "kpi_border": "#1e293b",
        "title": "#f1f5f9",
        "muted": "#8b9db8",
        "accent": "#38bdf8",
        "accent_soft": "rgba(56,189,248,0.16)",
        "path_line": "rgba(148,163,184,0.18)",
        "cell_0_a": "#151d2e",
        "cell_0_b": "#192236",
        "cell_border": "#253149",
        "cell_sheen": "rgba(255,255,255,0.04)",
        "cell_text": "#5c6f8d",
        "cell_text_active": "#062212",
        "cell_text_active_soft": "#d1fae5",
        "levels": {
            1: "#0f4c2f",
            2: "#0a7c42",
            3: "#22c55e",
            4: "#4ade80",
        },
        "level_border": {
            1: "#166534",
            2: "#16a34a",
            3: "#4ade80",
            4: "#86efac",
        },
        "ladder_shadow": "rgba(0,0,0,0.55)",
        "ladder_dark": "#b45309",
        "ladder_base": "#f59e0b",
        "ladder_hi": "#fde68a",
        "ladder_rung": "#fbbf24",
        "snake_palettes": [
            ("#a78bfa", "#34d399", "#090d16", "#ede9fe"),
            ("#fb7185", "#f59e0b", "#140910", "#ffe4e6"),
            ("#38bdf8", "#a78bfa", "#071019", "#e0f2fe"),
        ],
        "pawn_core": "#f43f5e",
        "pawn_hi": "#fda4af",
        "pawn_rim": "#ffffff",
        "pawn_halo": "rgba(244,63,94,0.42)",
        "die_bg": "#0b101b",
        "die_top": "#172033",
        "die_border": "#334155",
        "die_pip": "#38bdf8",
        "win": "#fbbf24",
        "win_bg": "#2b2110",
        "win_border": "#fbbf24",
        "start_bg": "#0e2236",
        "start_border": "#38bdf8",
        "status_bg": "#0b101b",
        "status_border": "#26344d",
        "snake_txt": "#fb7185",
        "bar_track": "#1e293b",
    },
    "light": {
        "bg_a": "#ffffff",
        "bg_b": "#f8fafc",
        "border": "#cbd5e1",
        "glow_a": "rgba(14,165,233,0.12)",
        "glow_b": "rgba(124,58,237,0.09)",
        "glow_win": "rgba(245,158,11,0.16)",
        "panel_bg": "#f1f5f9",
        "panel_border": "#dbe3ee",
        "kpi_bg": "#ffffff",
        "kpi_border": "#e2e8f0",
        "title": "#0f172a",
        "muted": "#64748b",
        "accent": "#0284c7",
        "accent_soft": "rgba(2,132,199,0.10)",
        "path_line": "rgba(100,116,139,0.20)",
        "cell_0_a": "#edf2f7",
        "cell_0_b": "#e5ebf3",
        "cell_border": "#d5dee9",
        "cell_sheen": "rgba(255,255,255,0.65)",
        "cell_text": "#64748b",
        "cell_text_active": "#ffffff",
        "cell_text_active_soft": "#064e3b",
        "levels": {
            1: "#bbf7d0",
            2: "#4ade80",
            3: "#16a34a",
            4: "#15803d",
        },
        "level_border": {
            1: "#86efac",
            2: "#22c55e",
            3: "#15803d",
            4: "#14532d",
        },
        "ladder_shadow": "rgba(15,23,42,0.20)",
        "ladder_dark": "#92400e",
        "ladder_base": "#d97706",
        "ladder_hi": "#fef3c7",
        "ladder_rung": "#f59e0b",
        "snake_palettes": [
            ("#7c3aed", "#059669", "#1e1b4b", "#f3e8ff"),
            ("#e11d48", "#d97706", "#4c0519", "#ffe4e6"),
            ("#0284c7", "#7c3aed", "#0c4a6e", "#e0f2fe"),
        ],
        "pawn_core": "#e11d48",
        "pawn_hi": "#fda4af",
        "pawn_rim": "#ffffff",
        "pawn_halo": "rgba(225,29,72,0.28)",
        "die_bg": "#ffffff",
        "die_top": "#f8fafc",
        "die_border": "#cbd5e1",
        "die_pip": "#0284c7",
        "win": "#d97706",
        "win_bg": "#fef3c7",
        "win_border": "#f59e0b",
        "start_bg": "#e0f2fe",
        "start_border": "#0284c7",
        "status_bg": "#ffffff",
        "status_border": "#d5dee9",
        "snake_txt": "#e11d48",
        "bar_track": "#dbe3ee",
    },
}


def tile_to_grid(tile: int):
    idx = tile - 1
    row = idx // COLS
    offset = idx % COLS
    col = offset if row % 2 == 0 else (COLS - 1 - offset)
    return col, row


def tile_rect(tile: int):
    col, row_from_bottom = tile_to_grid(tile)
    row_from_top = (ROWS - 1) - row_from_bottom
    x = BOARD_X + col * (CELL_W + GAP)
    y = BOARD_Y + row_from_top * (CELL_H + GAP)
    return x, y


def tile_center(tile: int):
    x, y = tile_rect(tile)
    return x + CELL_W / 2.0, y + CELL_H / 2.0


def fetch_contributions_html(username: str) -> str:
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_contributions(html: str):
    total_match = re.search(
        r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html, re.I
    )
    total_contribs = int(total_match.group(1).replace(",", "")) if total_match else 0

    pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not pairs:
        raw = re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
        pairs = [(d, l) for l, d in raw]

    day_map = {}
    for date_str, lvl_str in pairs:
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d").date()
            day_map[dt] = max(day_map.get(dt, 0), int(lvl_str))
        except ValueError:
            continue

    if not day_map:
        return total_contribs, [0] * TOTAL_CELLS, 0, 0

    sorted_dates = sorted(day_map.keys())
    end_date = sorted_dates[-1]

    best_streak = 0
    cur_streak = 0
    prev = None
    for d in sorted_dates:
        if day_map[d] > 0:
            cur_streak = cur_streak + 1 if (prev and (d - prev).days == 1) else 1
            best_streak = max(best_streak, cur_streak)
        else:
            cur_streak = 0
        prev = d

    start_date = end_date - timedelta(days=TOTAL_CELLS * 7 - 1)
    tile_levels = []
    for w in range(TOTAL_CELLS):
        w_start = start_date + timedelta(days=w * 7)
        max_lvl = max(
            (day_map.get(w_start + timedelta(days=o), 0) for o in range(7)),
            default=0,
        )
        tile_levels.append(max_lvl)

    active_weeks = sum(1 for lvl in tile_levels if lvl > 0)
    return total_contribs, tile_levels, active_weeks, best_streak


def ease_in_out(u: float) -> float:
    return u * u * (3.0 - 2.0 * u)


def cubic_point(p0, p1, p2, p3, u: float):
    m = 1.0 - u
    return (
        m**3 * p0[0] + 3 * m**2 * u * p1[0] + 3 * m * u**2 * p2[0] + u**3 * p3[0],
        m**3 * p0[1] + 3 * m**2 * u * p1[1] + 3 * m * u**2 * p2[1] + u**3 * p3[1],
    )


def cubic_tangent(p0, p1, p2, p3, u: float):
    m = 1.0 - u
    return (
        3 * m**2 * (p1[0] - p0[0]) + 6 * m * u * (p2[0] - p1[0]) + 3 * u**2 * (p3[0] - p2[0]),
        3 * m**2 * (p1[1] - p0[1]) + 6 * m * u * (p2[1] - p1[1]) + 3 * u**2 * (p3[1] - p2[1]),
    )


def snake_curve(head_tile: int, tail_tile: int, bend: float):
    hx, hy = tile_center(head_tile)
    tx, ty = tile_center(tail_tile)
    dx, dy = tx - hx, ty - hy
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    c1 = (hx + dx * 0.28 + nx * bend, hy + dy * 0.28 + ny * bend)
    c2 = (hx + dx * 0.72 - nx * bend, hy + dy * 0.72 - ny * bend)
    return (hx, hy), c1, c2, (tx, ty)


def build_tapered_snake_path(p0, p1, p2, p3, samples=28, r_head=6.4, r_tail=1.4):
    left = []
    right = []
    spine = []
    for i in range(samples + 1):
        u = i / samples
        x, y = cubic_point(p0, p1, p2, p3, u)
        tx, ty = cubic_tangent(p0, p1, p2, p3, u)
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        # Plump curve tapering smoothly to a pointy tail
        r = r_tail + (r_head - r_tail) * ((1.0 - u) ** 0.72)
        if u < 0.08:
            r *= 0.85 + 0.15 * (u / 0.08)
        left.append((x + nx * r, y + ny * r))
        right.append((x - nx * r, y - ny * r))
        spine.append((x, y, nx, ny, r, u))

    pts = left + list(reversed(right))
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(
        f"L {px:.1f} {py:.1f}" for px, py in pts[1:]
    ) + " Z"
    return d, spine


def render_ladder(start_tile: int, end_tile: int, t: dict) -> str:
    x1, y1 = tile_center(start_tile)
    x2, y2 = tile_center(end_tile)
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    half_w = 9.0

    lx1, ly1 = x1 + nx * half_w, y1 + ny * half_w
    lx2, ly2 = x2 + nx * half_w, y2 + ny * half_w
    rx1, ry1 = x1 - nx * half_w, y1 - ny * half_w
    rx2, ry2 = x2 - nx * half_w, y2 - ny * half_w

    num_rungs = max(5, int(L // 19))
    parts = ['<g class="ladder">']

    # Soft ground shadow
    for ax, ay, bx, by in ((lx1, ly1, lx2, ly2), (rx1, ry1, rx2, ry2)):
        parts.append(
            f'<line x1="{ax+3:.1f}" y1="{ay+3.5:.1f}" x2="{bx+3:.1f}" y2="{by+3.5:.1f}" '
            f'stroke="{t["ladder_shadow"]}" stroke-width="5.2" stroke-linecap="round"/>'
        )

    # Beveled rungs with highlight
    for i in range(1, num_rungs):
        frac = i / num_rungs
        px = x1 + dx * frac
        py = y1 + dy * frac
        ax, ay = px + nx * (half_w - 0.5), py + ny * (half_w - 0.5)
        bx, by = px - nx * (half_w - 0.5), py - ny * (half_w - 0.5)
        parts.append(
            f'<line x1="{ax+1.5:.1f}" y1="{ay+2.0:.1f}" x2="{bx+1.5:.1f}" y2="{by+2.0:.1f}" '
            f'stroke="{t["ladder_shadow"]}" stroke-width="3.6" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="{t["ladder_dark"]}" stroke-width="4.4" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="{t["ladder_rung"]}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{ax-ux*0.7:.1f}" y1="{ay-uy*0.7:.1f}" x2="{bx-ux*0.7:.1f}" y2="{by-uy*0.7:.1f}" '
            f'stroke="{t["ladder_hi"]}" stroke-width="0.9" stroke-linecap="round" opacity="0.8"/>'
        )

    # 3D rails (dark outline -> base -> specular sheen)
    for ax, ay, bx, by in ((lx1, ly1, lx2, ly2), (rx1, ry1, rx2, ry2)):
        parts.append(
            f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="{t["ladder_dark"]}" stroke-width="5.6" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="{t["ladder_base"]}" stroke-width="3.6" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{ax-nx*0.7:.1f}" y1="{ay-ny*0.7:.1f}" x2="{bx-nx*0.7:.1f}" y2="{by-ny*0.7:.1f}" '
            f'stroke="{t["ladder_hi"]}" stroke-width="1.0" stroke-linecap="round" opacity="0.85"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def render_snake(idx: int, head_tile: int, tail_tile: int, bend: float, t: dict) -> str:
    p0, p1, p2, p3 = snake_curve(head_tile, tail_tile, bend)
    body_path, spine = build_tapered_snake_path(p0, p1, p2, p3)
    c_head, c_tail, c_out, c_spot = t["snake_palettes"][idx % len(t["snake_palettes"])]
    grad_id = f"snkG{idx}"

    # Diamond scale markings along the spine
    spots = []
    for k in range(3, len(spine) - 3, 3):
        x, y, _, _, r, _ = spine[k]
        spots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(1.2, r*0.42):.1f}" '
            f'fill="{c_spot}" opacity="0.62"/>'
        )

    # Head angle points forward (away from body)
    tx, ty = cubic_tangent(p0, p1, p2, p3, 0.0)
    angle = math.degrees(math.atan2(ty, tx))
    hx, hy = p0
    tongue_delay = idx * 0.85

    return f"""<g class="snake">
  <path d="{body_path}" fill="{t['ladder_shadow']}" transform="translate(2.5,3)"/>
  <path d="{body_path}" fill="url(#{grad_id})" stroke="{c_out}" stroke-width="1.6" stroke-linejoin="round"/>
  {"".join(spots)}
  <g transform="translate({hx:.1f},{hy:.1f}) rotate({angle:.1f})">
    <path class="tongue" style="animation-delay:{tongue_delay:.2f}s" d="M -8.5 0 L -15.5 0 M -15.5 0 L -19 -3.2 M -15.5 0 L -19 3.2" stroke="#f43f5e" stroke-width="1.5" stroke-linecap="round" fill="none"/>
    <ellipse cx="0" cy="1.8" rx="9.8" ry="7.4" fill="{t['ladder_shadow']}"/>
    <path d="M 8 0 C 7 -6.8, -4 -7.5, -10.2 -2.2 C -11.4 -0.9, -11.4 0.9, -10.2 2.2 C -4 7.5, 7 6.8, 8 0 Z" fill="{c_head}" stroke="{c_out}" stroke-width="1.6"/>
    <ellipse cx="1.5" cy="-2.2" rx="4.2" ry="1.8" fill="rgba(255,255,255,0.22)"/>
    <circle cx="-2.6" cy="-3.4" r="2.6" fill="#ffffff" stroke="{c_out}" stroke-width="0.7"/>
    <circle cx="-2.6" cy="3.4" r="2.6" fill="#ffffff" stroke="{c_out}" stroke-width="0.7"/>
    <circle cx="-3.4" cy="-3.4" r="1.2" fill="#0f172a"/>
    <circle cx="-3.4" cy="3.4" r="1.2" fill="#0f172a"/>
    <circle cx="-3.9" cy="-3.9" r="0.45" fill="#ffffff"/>
    <circle cx="-3.9" cy="2.9" r="0.45" fill="#ffffff"/>
  </g>
</g>"""


def build_die_faces(t: dict) -> str:
    pips = {
        1: [(26, 26)],
        2: [(14, 14), (38, 38)],
        3: [(14, 14), (26, 26), (38, 38)],
        4: [(14, 14), (38, 14), (14, 38), (38, 38)],
        5: [(14, 14), (38, 14), (26, 26), (14, 38), (38, 38)],
        6: [(14, 12), (38, 12), (14, 26), (38, 26), (14, 40), (38, 40)],
    }
    out = []
    for n in range(1, 7):
        circles = "".join(
            f'<circle cx="{cx}" cy="{cy}" r="4.3" fill="{t["die_pip"]}"/>'
            for cx, cy in pips[n]
        )
        out.append(f'<g class="die-face" id="die-{n}">{circles}</g>')
    return "\n".join(out)


def build_confetti(cx: float, cy: float, t: dict) -> str:
    specs = [
        (-28, -22, t["win"], 3.2),
        (28, -20, t["accent"], 3.0),
        (-22, 22, t["pawn_core"], 2.8),
        (26, 18, "#4ade80", 3.0),
        (0, -30, "#a78bfa", 2.8),
        (-34, 2, "#38bdf8", 2.5),
        (34, -2, "#fb7185", 2.5),
        (12, 28, t["win"], 2.6),
    ]
    return "\n".join(
        f'<circle class="conf" cx="{cx+dx:.1f}" cy="{cy+dy:.1f}" r="{r}" fill="{c}"/>'
        for dx, dy, c, r in specs
    )


def build_animations():
    """
    Everything runs on a single 20s LINEAR clock so pawn, die, progress bar,
    and status pill stay millisecond-synchronized with zero drift!
    Smooth hop/slide easing is baked directly into the sampled pawn keyframes.
    """
    bends = {39: -34.0, 48: 30.0, 37: -26.0}
    dur_map = {"roll": 8.0, "ladder": 6.5, "snake": 7.5}
    pause_after = 2.0

    pawn_stops = []     # (pct, x, y)
    prog_stops = []     # (pct, tile_frac)
    event_windows = []  # (start_pct, end_pct, die_val, label, kind)
    roll_pulses = []    # pct instants when die shakes

    t_pct = 0.0
    sx, sy = tile_center(1)
    pawn_stops.append((0.0, sx, sy))
    prog_stops.append((0.0, 1.0))
    t_pct += 2.0
    pawn_stops.append((t_pct, sx, sy))
    prog_stops.append((t_pct, 1.0))

    for kind, src, dst, die_val, label, tone in PLAY_EVENTS:
        w_start = t_pct
        step_dur = dur_map[kind]
        if kind == "roll":
            roll_pulses.append(w_start)
            steps = dst - src
            per_hop = step_dur / steps
            for s in range(1, steps + 1):
                px, py = tile_center(src + s - 1)
                tx, ty = tile_center(src + s)
                for k in range(1, 5):
                    u = k / 4.0
                    eu = ease_in_out(u)
                    arc = -11.0 * math.sin(math.pi * u)
                    hx = px + (tx - px) * eu
                    hy = py + (ty - py) * eu + arc
                    pawn_stops.append((t_pct + (s - 1 + u) * per_hop, hx, hy))
                prog_stops.append((t_pct + s * per_hop, float(src + s)))
            t_pct += step_dur
        elif kind == "ladder":
            px, py = tile_center(src)
            tx, ty = tile_center(dst)
            for k in range(1, 9):
                u = k / 8.0
                eu = ease_in_out(u)
                pawn_stops.append((t_pct + u * step_dur, px + (tx - px) * eu, py + (ty - py) * eu))
            prog_stops.append((t_pct + step_dur, float(dst)))
            t_pct += step_dur
        elif kind == "snake":
            p0, p1, p2, p3 = snake_curve(src, dst, bends[src])
            for k in range(1, 13):
                u = k / 12.0
                eu = ease_in_out(u)
                bx, by = cubic_point(p0, p1, p2, p3, eu)
                pawn_stops.append((t_pct + u * step_dur, bx, by))
            prog_stops.append((t_pct + step_dur, float(dst)))
            t_pct += step_dur

        w_end = t_pct + pause_after
        if dst == 50:
            w_end = 100.0
        event_windows.append((w_start, w_end, die_val, label, tone))
        lx, ly = tile_center(dst)
        pawn_stops.append((min(w_end, 99.0), lx, ly))
        prog_stops.append((min(w_end, 99.0), float(dst)))
        t_pct = w_end

    total_time = pawn_stops[-1][0]
    norm = 1.0 if total_time <= 100.0 else (97.0 / total_time)

    # Pawn keyframes
    pawn_kf = []
    last_p = -1.0
    for pct, x, y in pawn_stops:
        p = round(min(97.5, pct * norm), 2)
        if p <= last_p:
            continue
        last_p = p
        pawn_kf.append(f"  {p:.2f}% {{ transform: translate({x:.1f}px, {y:.1f}px); }}")
    wx, wy = tile_center(50)
    pawn_kf.append(f"  98.80% {{ transform: translate({wx:.1f}px, {wy:.1f}px); }}")
    pawn_kf.append(f"  100.00% {{ transform: translate({sx:.1f}px, {sy:.1f}px); }}")

    # Progress bar keyframes (width 0..184)
    prog_kf = []
    last_p = -1.0
    for pct, tile_f in prog_stops:
        p = round(min(98.5, pct * norm), 2)
        if p <= last_p:
            continue
        last_p = p
        scale = max(0.04, min(1.0, tile_f / 50.0))
        prog_kf.append(f"  {p:.2f}% {{ transform: scaleX({scale:.3f}); }}")
    prog_kf.append("  100.00% { transform: scaleX(0.040); }")

    # Die shake keyframes on each roll
    shake_kf = ["  0% { transform: rotate(0deg) scale(1); }"]
    for rp in roll_pulses:
        a = round(rp * norm, 2)
        if a + 2.2 < 99.0:
            shake_kf.append(f"  {max(0.05, a-0.2):.2f}% {{ transform: rotate(0deg) scale(1); }}")
            shake_kf.append(f"  {a+0.4:.2f}% {{ transform: rotate(-14deg) scale(1.10); }}")
            shake_kf.append(f"  {a+0.9:.2f}% {{ transform: rotate(12deg) scale(0.95); }}")
            shake_kf.append(f"  {a+1.4:.2f}% {{ transform: rotate(-6deg) scale(1.04); }}")
            shake_kf.append(f"  {a+1.9:.2f}% {{ transform: rotate(0deg) scale(1); }}")
    shake_kf.append("  100% { transform: rotate(0deg) scale(1); }")

    # Merged die face visibility
    die_css = []
    for fv in range(1, 7):
        ranges = []
        for a, b, d, _, _ in event_windows:
            if d != fv:
                continue
            ra = round(a * norm, 2)
            rb = round(min(99.5, b * norm), 2)
            if ranges and ra <= ranges[-1][1] + 0.15:
                ranges[-1] = (ranges[-1][0], max(ranges[-1][1], rb))
            else:
                ranges.append((ra, rb))
        if not ranges:
            die_css.append(f"#die-{fv} {{ opacity: 0; }}")
            continue
        lines = ["  0% { opacity: 0; }"]
        for ra, rb in ranges:
            lines.append(f"  {max(0.01, ra-0.05):.2f}% {{ opacity: 0; }}")
            lines.append(f"  {ra:.2f}%, {rb:.2f}% {{ opacity: 1; }}")
            lines.append(f"  {min(99.9, rb+0.05):.2f}% {{ opacity: 0; }}")
        lines.append("  100% { opacity: 0; }")
        die_css.append(f"@keyframes showDie{fv} {{\n" + "\n".join(lines) + "\n}")
        die_css.append(f"#die-{fv} {{ animation: showDie{fv} 20s linear infinite; }}")

    # Status message visibility
    msg_css = []
    msg_meta = []
    for idx, (a, b, _, label, tone) in enumerate(event_windows):
        sa = round(a * norm, 2)
        sb = round(min(99.4, b * norm), 2)
        msg_css.append(
            f"@keyframes showMsg{idx} {{\n"
            f"  0%, {max(0.0, sa-0.1):.2f}% {{ opacity: 0; }}\n"
            f"  {sa:.2f}%, {sb:.2f}% {{ opacity: 1; }}\n"
            f"  {min(99.9, sb+0.1):.2f}%, 100% {{ opacity: 0; }}\n"
            f"}}"
        )
        msg_css.append(f"#msg-{idx} {{ opacity: 0; animation: showMsg{idx} 20s linear infinite; }}")
        msg_meta.append((idx, label, tone))

    win_start = round(event_windows[-1][0] * norm, 2)
    css = (
        "@keyframes movePawn {\n" + "\n".join(pawn_kf) + "\n}\n"
        "@keyframes progFill {\n" + "\n".join(prog_kf) + "\n}\n"
        "@keyframes dieShake {\n" + "\n".join(shake_kf) + "\n}\n"
        f"@keyframes winBurst {{\n"
        f"  0%, {max(0.0, win_start+4.0):.2f}% {{ opacity: 0; transform: scale(0.5); }}\n"
        f"  {min(96.0, win_start+6.0):.2f}% {{ opacity: 0.95; transform: scale(1.1); }}\n"
        f"  99.0%, 100% {{ opacity: 0; transform: scale(1.85); }}\n"
        f"}}\n"
        f"@keyframes confPop {{\n"
        f"  0%, {max(0.0, win_start+4.2):.2f}% {{ opacity: 0; transform: scale(0.2); }}\n"
        f"  {min(95.5, win_start+6.5):.2f}% {{ opacity: 1; transform: scale(1.15); }}\n"
        f"  {min(99.0, win_start+9.0):.2f}%, 100% {{ opacity: 0; transform: scale(0.4); }}\n"
        f"}}\n"
        "@keyframes haloPulse { 0%,100% { transform: scale(0.92); opacity: 0.45; } 50% { transform: scale(1.38); opacity: 0.12; } }\n"
        "@keyframes spotPulse { 0%,100% { opacity: 0.25; transform: scale(0.9); } 50% { opacity: 0.78; transform: scale(1.15); } }\n"
        "@keyframes tongueFlick { 0%,74%,100% { opacity: 0; } 78%,88% { opacity: 1; } 92%,96% { opacity: 0.2; } }\n"
        "@keyframes liveDot { 0%,100% { opacity: 1; } 50% { opacity: 0.35; } }\n"
        "#pawn { animation: movePawn 20s linear infinite; }\n"
        "#pawn-halo { transform-box: fill-box; transform-origin: center; animation: haloPulse 1.6s ease-in-out infinite; }\n"
        "#prog-bar { transform-box: fill-box; transform-origin: left center; animation: progFill 20s linear infinite; }\n"
        "#die-box { transform-box: fill-box; transform-origin: center; animation: dieShake 20s linear infinite; }\n"
        "#win-ring { transform-box: fill-box; transform-origin: center; animation: winBurst 20s ease-out infinite; }\n"
        ".conf { transform-box: fill-box; transform-origin: center; animation: confPop 20s ease-out infinite; }\n"
        ".spot-ring { transform-box: fill-box; transform-origin: center; animation: spotPulse 2.4s ease-in-out infinite; }\n"
        ".tongue { animation: tongueFlick 3.0s linear infinite; }\n"
        ".live-dot { animation: liveDot 1.6s ease-in-out infinite; }\n"
        ".die-face { opacity: 0; }\n"
        + "\n".join(die_css)
        + "\n"
        + "\n".join(msg_css)
    )
    return css, msg_meta


def generate_svg(
    username: str,
    theme_name: str,
    total_contribs: int,
    tile_levels: list,
    active_weeks: int,
    best_streak: int,
) -> str:
    t = THEMES[theme_name]
    css, msg_meta = build_animations()

    # Snake gradients
    snk_grads = []
    for i, (c_head, c_tail, _, _) in enumerate(t["snake_palettes"]):
        snk_grads.append(
            f'<linearGradient id="snkG{i}" x1="0" y1="0" x2="0.4" y2="1">'
            f'<stop offset="0%" stop-color="{c_head}"/>'
            f'<stop offset="100%" stop-color="{c_tail}"/>'
            f'</linearGradient>'
        )

    # Subtle boustrophedon guide path connecting tile centers 1..50
    path_pts = [tile_center(i) for i in range(1, TOTAL_CELLS + 1)]
    guide_d = (
        f"M {path_pts[0][0]:.1f} {path_pts[0][1]:.1f} "
        + " ".join(f"L {x:.1f} {y:.1f}" for x, y in path_pts[1:])
    )

    ladder_bases = {s for s, _ in LADDERS}
    snake_heads = {h for h, _, _ in SNAKES}

    tiles_svg = []
    for tile in range(1, TOTAL_CELLS + 1):
        x, y = tile_rect(tile)
        col, row_b = tile_to_grid(tile)
        lvl = tile_levels[tile - 1]
        if tile == 50:
            fill, stroke, sw, num_c = t["win_bg"], t["win_border"], "1.8", t["win"]
        elif tile == 1:
            fill, stroke, sw, num_c = t["start_bg"], t["start_border"], "1.8", t["accent"]
        elif lvl > 0:
            fill = t["levels"][lvl]
            stroke = t["level_border"][lvl]
            sw = "1.2"
            num_c = t["cell_text_active"] if lvl >= 3 else t["cell_text_active_soft"]
        else:
            fill = t["cell_0_a"] if (col + row_b) % 2 == 0 else t["cell_0_b"]
            stroke = t["cell_border"]
            sw = "1"
            num_c = t["cell_text"]

        tiles_svg.append(
            f'<rect x="{x}" y="{y}" width="{CELL_W}" height="{CELL_H}" rx="8" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        # Subtle top glass sheen
        tiles_svg.append(
            f'<rect x="{x+2}" y="{y+1.5}" width="{CELL_W-4}" height="10" rx="5" '
            f'fill="{t["cell_sheen"]}"/>'
        )
        # Tile number
        tiles_svg.append(
            f'<text x="{x+6.5}" y="{y+13.5}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
            f'font-size="9" font-weight="700" fill="{num_c}">{tile:02d}</text>'
        )

        # Subtle pulsing dot on ladder bases / snake heads
        cx, cy = tile_center(tile)
        if tile in ladder_bases:
            tiles_svg.append(
                f'<circle class="spot-ring" cx="{cx:.1f}" cy="{cy:.1f}" r="14" '
                f'fill="none" stroke="{t["ladder_base"]}" stroke-width="1.6"/>'
            )
        elif tile in snake_heads:
            tiles_svg.append(
                f'<circle class="spot-ring" cx="{cx:.1f}" cy="{cy:.1f}" r="15" '
                f'fill="none" stroke="{t["snake_txt"]}" stroke-width="1.6"/>'
            )

        if tile == 1:
            tiles_svg.append(
                f'<text x="{cx:.1f}" y="{y+36}" text-anchor="middle" '
                f'font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="8.5" '
                f'font-weight="800" letter-spacing="0.6" fill="{t["accent"]}">START</text>'
            )
        elif tile == 50:
            # Crisp vector crown/trophy icon
            tiles_svg.append(
                f'<path d="M {cx-8:.1f} {y+37} L {cx-10:.1f} {y+25} L {cx-4:.1f} {y+29.5} '
                f'L {cx:.1f} {y+22} L {cx+4:.1f} {y+29.5} L {cx+10:.1f} {y+25} '
                f'L {cx+8:.1f} {y+37} Z" fill="{t["win"]}"/>'
            )

    ladders_svg = "\n".join(render_ladder(s, e, t) for s, e in LADDERS)
    snakes_svg = "\n".join(
        render_snake(i, h, tail, bend, t) for i, (h, tail, bend) in enumerate(SNAKES)
    )
    win_cx, win_cy = tile_center(50)

    msg_svg = []
    for idx, label, tone in msg_meta:
        dot_c = (
            t["win"]
            if tone == "win"
            else t["ladder_base"]
            if tone == "ladder"
            else t["snake_txt"]
            if tone == "snake"
            else t["accent"]
        )
        txt_c = (
            t["win"]
            if tone == "win"
            else t["ladder_dark"] if (tone == "ladder" and theme_name == "light")
            else t["ladder_base"] if tone == "ladder"
            else t["snake_txt"] if tone == "snake"
            else t["title"]
        )
        msg_svg.append(
            f'<g id="msg-{idx}">'
            f'<circle cx="670" cy="182" r="3.6" fill="{dot_c}"/>'
            f'<text x="752" y="185.5" text-anchor="middle" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.2" '
            f'font-weight="700" fill="{txt_c}">{label}</text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Animated Snakes and Ladders GitHub Contribution Board for {username}">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_a']}"/>
      <stop offset="100%" stop-color="{t['bg_b']}"/>
    </linearGradient>
    <linearGradient id="dieGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['die_top']}"/>
      <stop offset="100%" stop-color="{t['die_bg']}"/>
    </linearGradient>
    <linearGradient id="progGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="55%" stop-color="#22c55e"/>
      <stop offset="100%" stop-color="{t['win']}"/>
    </linearGradient>
    <radialGradient id="glowA" cx="0.12" cy="0.88" r="0.48">
      <stop offset="0%" stop-color="{t['glow_a']}"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    <radialGradient id="glowB" cx="0.65" cy="0.18" r="0.42">
      <stop offset="0%" stop-color="{t['glow_win']}"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    {"".join(snk_grads)}
  </defs>
  <style>{css}</style>

  <!-- Card & Ambient Glow -->
  <rect x="0.75" y="0.75" width="{SVG_W-1.5}" height="{SVG_H-1.5}" rx="18" fill="url(#bgGrad)" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="1" y="1" width="{SVG_W-2}" height="{SVG_H-2}" rx="18" fill="url(#glowA)"/>
  <rect x="1" y="1" width="{SVG_W-2}" height="{SVG_H-2}" rx="18" fill="url(#glowB)"/>

  <!-- Header -->
  <rect x="24" y="16" width="22" height="22" rx="6" fill="{t['accent_soft']}" stroke="{t['accent']}" stroke-width="1"/>
  <circle cx="31.5" cy="23.5" r="1.9" fill="{t['accent']}"/>
  <circle cx="38.5" cy="30.5" r="1.9" fill="{t['accent']}"/>
  <circle cx="35" cy="27" r="1.9" fill="{t['accent']}"/>
  <text x="54" y="31.5" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="13.5" font-weight="800" letter-spacing="0.5" fill="{t['title']}">SNAKES &amp; LADDERS</text>
  <text x="206" y="31.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" fill="{t['muted']}">·  50-Week Contribution Quest</text>
  <rect x="502" y="17" width="116" height="21" rx="10.5" fill="{t['accent_soft']}"/>
  <text x="560" y="31" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.2" font-weight="700" fill="{t['accent']}">@{username}</text>

  <!-- Board Tiles -->
  <g id="board">
    {"".join(tiles_svg)}
  </g>

  <!-- Subtle Flow Guide -->
  <path d="{guide_d}" fill="none" stroke="{t['path_line']}" stroke-width="1.4" stroke-dasharray="3 5" stroke-linejoin="round"/>

  <!-- Ladders -->
  {ladders_svg}

  <!-- Illustrated Tapered Snakes -->
  {snakes_svg}

  <!-- Celebration Burst on Tile 50 -->
  <circle id="win-ring" cx="{win_cx:.1f}" cy="{win_cy:.1f}" r="22" fill="none" stroke="{t['win']}" stroke-width="3.2"/>
  {build_confetti(win_cx, win_cy, t)}

  <!-- Animated Player Pawn -->
  <g id="pawn">
    <circle id="pawn-halo" cx="0" cy="0" r="14" fill="{t['pawn_halo']}"/>
    <circle cx="0" cy="2.2" r="9.6" fill="{t['ladder_shadow']}"/>
    <circle cx="0" cy="0" r="9.4" fill="{t['pawn_core']}" stroke="{t['pawn_rim']}" stroke-width="2.4"/>
    <circle cx="-2.6" cy="-2.8" r="2.8" fill="{t['pawn_hi']}" opacity="0.85"/>
  </g>

  <!-- Right HUD Panel -->
  <rect x="638" y="50" width="218" height="274" rx="14" fill="{t['panel_bg']}" stroke="{t['panel_border']}" stroke-width="1.2"/>

  <!-- Live Status Header -->
  <circle class="live-dot" cx="705" cy="70" r="3.4" fill="#22c55e"/>
  <text x="714" y="73.5" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="10" font-weight="800" letter-spacing="1.2" fill="{t['muted']}">LIVE MATCH</text>

  <!-- Animated Rolling Die -->
  <g transform="translate(721, 88)">
    <g id="die-box">
      <rect x="2" y="3" width="52" height="52" rx="12" fill="{t['ladder_shadow']}"/>
      <rect x="0" y="0" width="52" height="52" rx="12" fill="url(#dieGrad)" stroke="{t['die_border']}" stroke-width="1.8"/>
      {build_die_faces(t)}
    </g>
  </g>

  <!-- Dynamic Status Pill -->
  <rect x="655" y="166" width="184" height="32" rx="9" fill="{t['status_bg']}" stroke="{t['status_border']}" stroke-width="1.2"/>
  {"".join(msg_svg)}

  <!-- Synced Progress Bar -->
  <rect x="655" y="210" width="184" height="6" rx="3" fill="{t['bar_track']}"/>
  <rect id="prog-bar" x="655" y="210" width="184" height="6" rx="3" fill="url(#progGrad)"/>

  <!-- 3 KPI Mini-Cards -->
  <rect x="655" y="229" width="58" height="50" rx="9" fill="{t['kpi_bg']}" stroke="{t['kpi_border']}" stroke-width="1"/>
  <text x="684" y="253" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="14" font-weight="800" fill="{t['title']}">{total_contribs}</text>
  <text x="684" y="269" text-anchor="middle" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="8" font-weight="700" letter-spacing="0.4" fill="{t['muted']}">CONTRIB</text>

  <rect x="718" y="229" width="58" height="50" rx="9" fill="{t['kpi_bg']}" stroke="{t['kpi_border']}" stroke-width="1"/>
  <text x="747" y="253" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="14" font-weight="800" fill="{t['accent']}">{active_weeks}</text>
  <text x="747" y="269" text-anchor="middle" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="8" font-weight="700" letter-spacing="0.4" fill="{t['muted']}">ACTIVE WK</text>

  <rect x="781" y="229" width="58" height="50" rx="9" fill="{t['kpi_bg']}" stroke="{t['kpi_border']}" stroke-width="1"/>
  <text x="810" y="253" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="14" font-weight="800" fill="{t['win']}">{best_streak}d</text>
  <text x="810" y="269" text-anchor="middle" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="8" font-weight="700" letter-spacing="0.4" fill="{t['muted']}">STREAK 1Y</text>

  <!-- Clean Legend -->
  <rect x="659" y="296" width="10" height="10" rx="2.5" fill="{t['levels'][4]}"/>
  <text x="674" y="304.5" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="9.5" font-weight="600" fill="{t['muted']}">Commit</text>

  <line x1="726" y1="306" x2="732" y2="295" stroke="{t['ladder_base']}" stroke-width="2.2" stroke-linecap="round"/>
  <line x1="731.5" y1="306" x2="737.5" y2="295" stroke="{t['ladder_base']}" stroke-width="2.2" stroke-linecap="round"/>
  <text x="742.5" y="304.5" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="9.5" font-weight="600" fill="{t['muted']}">Ladder</text>

  <circle cx="793" cy="301" r="4.5" fill="{t['snake_palettes'][0][0]}"/>
  <text x="802" y="304.5" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="9.5" font-weight="600" fill="{t['muted']}">Snake</text>
</svg>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", default="Pranavhadole31")
    parser.add_argument("--html", default=None)
    parser.add_argument("--out-dir", default="dist")
    args = parser.parse_args()

    if args.html:
        with open(args.html, "r", encoding="utf-8", errors="replace") as f:
            html = f.read()
    else:
        html = fetch_contributions_html(args.user)

    total, tile_levels, active_weeks, best_streak = parse_contributions(html)
    os.makedirs(args.out_dir, exist_ok=True)

    for theme_name in ("dark", "light"):
        svg = generate_svg(
            username=args.user,
            theme_name=theme_name,
            total_contribs=total,
            tile_levels=tile_levels,
            active_weeks=active_weeks,
            best_streak=best_streak,
        )
        out_path = os.path.join(args.out_dir, f"snakes-and-ladders-{theme_name}.svg")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Wrote {out_path} ({len(svg)} bytes)")

    print(f"Stats: total={total}, active_weeks={active_weeks}, best_streak={best_streak}d")


if __name__ == "__main__":
    main()
