"""The Report — a designed, magazine-style PDF of your day.

Sections:
  1. Header band: cat logo, title, date + a live FOCUS SCORE ring
  2. Stat cards: active time / focus score / app switches / apps used
  3. "Your activity through the day" - hourly bar graph (peak hour in pink)
  4. "Where your time went" - donut chart + ranked app list
  5. "Your day, summarized" - the AI-written story of your day
  6. "How to improve" - 3 personalized Cat Coach tips in a highlight box

Everything is drawn with fpdf2 primitives - no image assets, no matplotlib.
"""

from datetime import datetime

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from . import config, database, summarizer

# Palette
INK = (30, 41, 59)            # slate-800, body text
MUTED = (100, 116, 139)       # slate-500, captions
BRAND = (79, 70, 229)         # indigo-600
BRAND_DARK = (67, 56, 202)    # indigo-700
BRAND_SOFT = (238, 242, 255)  # indigo-50, card background
PINK = (244, 114, 182)        # pink-400, accents / peak hour
PINK_SOFT = (252, 231, 243)   # pink-100, tips box
WHITE = (255, 255, 255)
# donut slice colors (top-5 apps)
SLICES = [(79, 70, 229), (244, 114, 182), (13, 148, 136),
          (245, 158, 11), (148, 163, 184)]

MARGIN = 12
PAGE_W = 210


def _safe(text: str) -> str:
    """fpdf2 built-in fonts are latin-1 only; replace anything else."""
    return text.encode("latin-1", "replace").decode("latin-1")


class _ReportPDF(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6,
                  "Generated locally by Desk Cat  -  reads your activity & notes to find "
                  "key points, skips password screens  -  logs auto-delete after delivery",
                  align="C")


# --------------------------------------------------------------------- #
#  Small drawing helpers                                                 #
# --------------------------------------------------------------------- #
def _draw_cat(pdf: FPDF, x: float, y: float, r: float = 6):
    """Minimalist cat face for the header, drawn with shapes."""
    pdf.set_fill_color(*WHITE)
    pdf.set_draw_color(*WHITE)
    pdf.polygon([(x - r * 0.9, y - r * 0.2), (x - r * 0.5, y - r * 1.4),
                 (x - r * 0.1, y - r * 0.6)], style="F")
    pdf.polygon([(x + r * 0.9, y - r * 0.2), (x + r * 0.5, y - r * 1.4),
                 (x + r * 0.1, y - r * 0.6)], style="F")
    pdf.ellipse(x - r, y - r * 0.7, r * 2, r * 1.7, style="F")
    pdf.set_fill_color(*BRAND)
    pdf.ellipse(x - r * 0.45, y - r * 0.15, r * 0.22, r * 0.30, style="F")
    pdf.ellipse(x + r * 0.23, y - r * 0.15, r * 0.22, r * 0.30, style="F")
    pdf.polygon([(x - r * 0.12, y + r * 0.42), (x + r * 0.12, y + r * 0.42),
                 (x, y + r * 0.62)], style="F")
    # blush
    pdf.set_fill_color(*PINK)
    pdf.ellipse(x - r * 0.78, y + r * 0.12, r * 0.30, r * 0.16, style="F")
    pdf.ellipse(x + r * 0.48, y + r * 0.12, r * 0.30, r * 0.16, style="F")


def _ring_arc(pdf: FPDF, cx: float, cy: float, r: float,
              start: float, end: float):
    """Outline arc that safely handles crossing the 360-degree boundary
    (fpdf2 draws angles above 360 wrong, so we split the arc in two)."""
    if end > 360:
        pdf.arc(cx - r, cy - r, r, b=r, start_angle=start, end_angle=360,
                style="D")
        pdf.arc(cx - r, cy - r, r, b=r, start_angle=0, end_angle=end - 360,
                style="D")
    else:
        pdf.arc(cx - r, cy - r, r, b=r, start_angle=start, end_angle=end,
                style="D")


def _focus_ring(pdf: FPDF, cx: float, cy: float, score: int, radius: float = 11):
    """Circular progress ring showing the focus score (drawn in the header)."""
    pdf.set_line_width(2.2)
    # pale full circle (track)
    pdf.set_draw_color(140, 134, 240)
    pdf.ellipse(cx - radius, cy - radius, radius * 2, radius * 2, style="D")
    # white arc for the score (starts at 12 o'clock)
    pdf.set_draw_color(*WHITE)
    if score >= 100:
        pdf.ellipse(cx - radius, cy - radius, radius * 2, radius * 2, style="D")
    else:
        _ring_arc(pdf, cx, cy, radius, 270, 270 + 360 * score / 100)
    pdf.set_line_width(0.2)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_xy(cx - radius, cy - 5)
    pdf.cell(radius * 2, 6, str(score), align="C")
    pdf.set_font("Helvetica", "", 5.5)
    pdf.set_xy(cx - radius, cy + 1.5)
    pdf.cell(radius * 2, 3, "FOCUS", align="C")


def _stat_card(pdf: FPDF, x: float, y: float, w: float, label: str, value: str,
               accent=BRAND):
    pdf.set_fill_color(*BRAND_SOFT)
    pdf.rect(x, y, w, 22, style="F", round_corners=True, corner_radius=2.5)
    pdf.set_fill_color(*accent)
    pdf.rect(x, y, w, 1.6, style="F", round_corners=True, corner_radius=0.8)
    pdf.set_xy(x, y + 5)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*accent)
    pdf.cell(w, 8, _safe(value), align="C")
    pdf.set_xy(x, y + 13)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(*MUTED)
    pdf.cell(w, 6, _safe(label.upper()), align="C")


def _section_title(pdf: FPDF, title: str):
    if pdf.get_y() > 240:
        pdf.add_page()
    pdf.ln(4)
    y = pdf.get_y()
    pdf.set_fill_color(*PINK)
    pdf.rect(MARGIN, y + 1.4, 1.6, 5.4, style="F", round_corners=True,
             corner_radius=0.8)
    pdf.set_x(MARGIN + 4)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*BRAND_DARK)
    pdf.cell(0, 8, _safe(title), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)


# --------------------------------------------------------------------- #
#  Graphs                                                                #
# --------------------------------------------------------------------- #
def _hourly_graph(pdf: FPDF, analysis: dict):
    """Bar chart: minutes of activity per hour; peak hour highlighted pink."""
    per_hour = analysis["per_hour"]
    if not per_hour:
        return
    hours = list(range(min(per_hour), max(per_hour) + 1))
    top = pdf.get_y()
    graph_h, base = 26, top + 30
    avail = PAGE_W - 2 * MARGIN
    bar_w = min(12.0, avail / len(hours) * 0.62)
    step = avail / len(hours)
    max_val = max(per_hour.values()) or 1

    # baseline
    pdf.set_draw_color(226, 232, 240)
    pdf.set_line_width(0.3)
    pdf.line(MARGIN, base, PAGE_W - MARGIN, base)

    for i, h in enumerate(hours):
        mins = per_hour.get(h, 0)
        x = MARGIN + i * step + (step - bar_w) / 2
        if mins:
            bh = max(1.6, graph_h * mins / max_val)
            color = PINK if h == analysis["peak_hour"] else BRAND
            pdf.set_fill_color(*color)
            pdf.rect(x, base - bh, bar_w, bh, style="F",
                     round_corners=True, corner_radius=min(1.4, bar_w / 3))
            pdf.set_font("Helvetica", "B", 6.5)
            pdf.set_text_color(*color)
            pdf.set_xy(x - 2, base - bh - 3.6)
            pdf.cell(bar_w + 4, 3, f"{round(mins)}", align="C")
        # hour label
        pdf.set_font("Helvetica", "", 6.5)
        pdf.set_text_color(*MUTED)
        pdf.set_xy(x - 2, base + 1)
        pdf.cell(bar_w + 4, 3, f"{h:02d}h", align="C")

    pdf.set_y(base + 6)
    # one-line analysis under the graph
    peak = analysis["peak_hour"]
    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(*MUTED)
    pdf.set_x(MARGIN)
    pdf.cell(0, 5, _safe(
        f"Peak hour: {peak:02d}:00   -   longest focus streak: "
        f"{analysis['longest_mins']} min on {analysis['longest_app']}   -   "
        f"{analysis['switches']} app switches "
        f"({analysis['switches_per_hour']}/hour)"),
        new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _donut_and_ranking(pdf: FPDF, stats: dict):
    """Left: donut chart of app share. Right: ranked list with mini bars."""
    apps = stats["top_apps"]
    if not apps:
        return
    total = sum(m for _, m in apps) or 1
    top = pdf.get_y() + 2
    cx, cy, r = MARGIN + 24, top + 22, 19

    # donut slices (solid_arc draws a pie sector; hole punched after).
    # fpdf2 mis-draws sectors whose angles pass 360, so split those in two.
    angle = 270.0
    pdf.set_draw_color(*WHITE)
    pdf.set_line_width(0.5)
    for i, (_, mins) in enumerate(apps):
        sweep = 360 * mins / total
        pdf.set_fill_color(*SLICES[i % len(SLICES)])
        pieces = [(angle, min(angle + sweep, 360.0))]
        if angle + sweep > 360:
            pieces.append((0.0, angle + sweep - 360))
        for a0, a1 in pieces:
            if a1 - a0 > 0.3:
                pdf.solid_arc(cx - r, cy - r, r, b=r,
                              start_angle=a0, end_angle=a1, style="FD")
        angle = (angle + sweep) % 360
    # punch the hole -> donut
    hole = r * 0.58
    pdf.set_fill_color(*WHITE)
    pdf.ellipse(cx - hole, cy - hole, hole * 2, hole * 2, style="F")
    hrs, mins = divmod(stats["active_minutes"], 60)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*INK)
    pdf.set_xy(cx - hole, cy - 4)
    pdf.cell(hole * 2, 4, f"{hrs}h{mins:02d}", align="C")
    pdf.set_font("Helvetica", "", 5.5)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(cx - hole, cy + 1)
    pdf.cell(hole * 2, 3, "TRACKED", align="C")

    # ranked list with mini bars on the right
    list_x = MARGIN + 52
    list_w = PAGE_W - MARGIN - list_x
    y = top + 1
    max_mins = apps[0][1] or 1
    for i, (app, mins_app) in enumerate(apps):
        color = SLICES[i % len(SLICES)]
        pct = round(100 * mins_app / total)
        pdf.set_fill_color(*color)
        pdf.rect(list_x, y + 1, 3, 3, style="F", round_corners=True,
                 corner_radius=1)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(*INK)
        pdf.set_xy(list_x + 5, y)
        pdf.cell(34, 5, _safe(app[:20]))
        bar_x = list_x + 41
        bar_avail = list_w - 41 - 24
        pdf.set_fill_color(*BRAND_SOFT)
        pdf.rect(bar_x, y + 1.2, bar_avail, 2.8, style="F",
                 round_corners=True, corner_radius=1.2)
        pdf.set_fill_color(*color)
        pdf.rect(bar_x, y + 1.2, max(2.0, bar_avail * mins_app / max_mins), 2.8,
                 style="F", round_corners=True, corner_radius=1.2)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(*MUTED)
        pdf.set_xy(bar_x + bar_avail + 1, y)
        pdf.cell(23, 5, f"{round(mins_app)}m ({pct}%)")
        y += 8.4

    pdf.set_y(max(cy + r, y) + 4)


def _tips_box(pdf: FPDF, tips: list[str]):
    """'How to improve' - Cat Coach highlight box with numbered tips."""
    # measure first so the rounded box wraps the content exactly
    pdf.set_font("Helvetica", "", 9.5)
    line_h = 5
    heights = []
    for tip in tips:
        lines = pdf.multi_cell(PAGE_W - 2 * MARGIN - 22, line_h, _safe(tip),
                               dry_run=True, output="LINES")
        heights.append(max(len(lines) * line_h, 6))
    box_h = 12 + sum(h + 3 for h in heights)

    if pdf.get_y() + box_h > 270:
        pdf.add_page()
    top = pdf.get_y() + 2
    pdf.set_fill_color(*PINK_SOFT)
    pdf.rect(MARGIN, top, PAGE_W - 2 * MARGIN, box_h, style="F",
             round_corners=True, corner_radius=3)

    pdf.set_xy(MARGIN + 7, top + 4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(219, 39, 119)  # pink-600
    pdf.cell(0, 6, "How to improve - tips from your Cat Coach")

    y = top + 12
    for i, (tip, h) in enumerate(zip(tips, heights), start=1):
        pdf.set_fill_color(*PINK)
        pdf.ellipse(MARGIN + 7, y + 0.4, 4.6, 4.6, style="F")
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*WHITE)
        pdf.set_xy(MARGIN + 7, y + 0.6)
        pdf.cell(4.6, 4.2, str(i), align="C")
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(*INK)
        pdf.set_xy(MARGIN + 15, y)
        pdf.multi_cell(PAGE_W - 2 * MARGIN - 22, line_h, _safe(tip))
        y += h + 3
    pdf.set_y(top + box_h + 4)


# --------------------------------------------------------------------- #
#  The report                                                            #
# --------------------------------------------------------------------- #
def build_report(since: datetime | None, range_label: str, hours_hint: float) -> str:
    """Generate the PDF and return its file path."""
    stats = database.get_stats(since)
    analysis = database.get_analysis(since)
    ai = summarizer.summarize(since, range_label, hours_hint)

    pdf = _ReportPDF(format="A4")
    pdf.set_auto_page_break(True, margin=20)
    pdf.add_page()

    # ----- Header band -----
    pdf.set_fill_color(*BRAND)
    pdf.rect(0, 0, PAGE_W, 42, style="F")
    pdf.set_fill_color(*BRAND_DARK)
    pdf.rect(0, 39.5, PAGE_W, 2.5, style="F")
    _draw_cat(pdf, x=24, y=20)
    pdf.set_xy(38, 9)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*WHITE)
    pdf.cell(0, 10, "Desk Cat", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(38)
    pdf.set_font("Helvetica", "", 10.5)
    pdf.cell(0, 7, _safe(f"{range_label}  -  {datetime.now():%A, %d %B %Y}  -  "
                         f"for {config.USER_NAME}"))
    _focus_ring(pdf, cx=PAGE_W - 26, cy=20, score=analysis["focus_score"])

    # ----- Stat cards -----
    cards_y = 49
    gap = 4
    card_w = (PAGE_W - 2 * MARGIN - 3 * gap) / 4
    hrs, mins = divmod(stats["active_minutes"], 60)
    _stat_card(pdf, MARGIN, cards_y, card_w,
               "Active time", f"{hrs}h {mins:02d}m")
    _stat_card(pdf, MARGIN + card_w + gap, cards_y, card_w,
               "Focus score", f"{analysis['focus_score']}/100", accent=PINK)
    _stat_card(pdf, MARGIN + 2 * (card_w + gap), cards_y, card_w,
               "App switches", str(analysis["switches"]))
    _stat_card(pdf, MARGIN + 3 * (card_w + gap), cards_y, card_w,
               "Apps used", str(stats["apps_used"]))
    pdf.set_y(cards_y + 24)

    # ----- Graphs -----
    if stats["samples"]:
        _section_title(pdf, "Your activity through the day")
        _hourly_graph(pdf, analysis)
        _section_title(pdf, "Where your time went")
        _donut_and_ranking(pdf, stats)

    # ----- AI summary -----
    _section_title(pdf, "Your day, summarized")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*INK)
    pdf.set_x(MARGIN)
    pdf.multi_cell(PAGE_W - 2 * MARGIN, 5.4, _safe(ai["summary"]))

    # ----- Improvement tips -----
    pdf.ln(2)
    _tips_box(pdf, ai["tips"])

    path = config.REPORTS_DIR / f"deskcat_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    pdf.output(str(path))
    return str(path)
