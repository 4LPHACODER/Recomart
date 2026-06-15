#!/usr/bin/env python3
"""Generate RecoMart capstone presentation and diagram assets."""

from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = Path(__file__).resolve().parent / "presentation_assets"
OUTPUT_PPTX = Path(__file__).resolve().parent / "RecoMart_Presentation.pptx"
LOGO_PATH = ROOT / "assets" / "RecoMart.png"

# RecoMart brand palette (view/theme.py)
BLUE = "#1B4F8A"
BLUE_DARK = "#153E6E"
GREEN = "#2ECC71"
GREEN_DARK = "#27AE60"
BG = "#F4F7FB"
TEXT = "#1A2B3C"
MUTED = "#6B7C93"
WHITE = "#FFFFFF"
BORDER = "#E2E8F0"


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _setup_matplotlib():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.facecolor": BG,
            "figure.facecolor": BG,
        }
    )


def _save_fig(path: Path, dpi: int = 180):
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=dpi, bbox_inches="tight", facecolor=BG)
    plt.close()


def _rounded_box(ax, xy, w, h, text, fc, ec=BLUE, fontsize=10, bold=False):
    box = FancyBboxPatch(
        xy,
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.5,
        edgecolor=ec,
        facecolor=fc,
    )
    ax.add_patch(box)
    weight = "bold" if bold else "normal"
    ax.text(
        xy[0] + w / 2,
        xy[1] + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=TEXT,
        fontweight=weight,
        wrap=True,
    )


def _arrow(ax, start, end, color=BLUE):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=14,
            linewidth=2,
            color=color,
        )
    )


def generate_mvc_diagram():
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("RecoMart MVC Architecture", fontsize=16, fontweight="bold", color=BLUE, pad=16)

    layers = [
        ("Administrator", BLUE_DARK, WHITE, 8.0, 8.6, 1.0),
        ("Views (Flet UI)", BLUE, WHITE, 7.2, 7.0, 1.2),
        ("Controllers", "#2E6DA4", WHITE, 7.2, 5.4, 1.2),
        ("Models (SQLAlchemy ORM)", GREEN_DARK, WHITE, 6.4, 3.8, 1.2),
        ("MySQL Database", "#1A5276", WHITE, 7.2, 2.2, 1.2),
    ]
    for label, fc, tc, w, y, h in layers:
        _rounded_box(ax, ((10 - w) / 2, y), w, h, label, fc, ec=fc, fontsize=12, bold=True)
        ax.text((10 - w) / 2 + w / 2, y + h / 2, label, ha="center", va="center", color=tc, fontsize=12, fontweight="bold")

    for y1, y2 in [(8.6, 8.2), (7.0, 6.6), (5.4, 5.0), (3.8, 3.4)]:
        _arrow(ax, (5, y1), (5, y2))

    modules = "Login | Dashboard | Products | Customers | Purchases\nRecommendations | Analytics | Algorithm Comparison"
    _rounded_box(ax, (0.4, 0.4), 9.2, 1.2, modules, WHITE, ec=GREEN, fontsize=9)
    _save_fig(ASSETS_DIR / "mvc_architecture.png")


def generate_erd_diagram():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("RecoMart Entity-Relationship Diagram", fontsize=16, fontweight="bold", color=BLUE, pad=16)

    entities = {
        "admins": (0.8, 7.5, ["id PK", "username", "password", "full_name"]),
        "products": (4.5, 7.5, ["id PK", "product_code", "product_name", "category", "brand", "unit_price", "rating", "stock_quantity"]),
        "customers": (8.2, 7.5, ["id PK", "customer_code", "full_name", "email", "phone", "address"]),
        "purchases": (3.2, 3.2, ["id PK", "invoice_no", "customer_id FK", "product_id FK", "quantity", "unit_price", "total_price", "purchase_date"]),
        "recommendations": (7.8, 3.2, ["id PK", "customer_id FK", "product_id FK", "algorithm_type", "recommendation_score"]),
    }

    for name, (x, y, fields) in entities.items():
        h = 0.35 + len(fields) * 0.38
        _rounded_box(ax, (x, y), 3.0, h, "", WHITE, ec=BLUE)
        ax.add_patch(FancyBboxPatch((x, y + h - 0.55), 3.0, 0.55, boxstyle="square,pad=0", facecolor=BLUE, edgecolor=BLUE))
        ax.text(x + 1.5, y + h - 0.28, name.upper(), ha="center", va="center", color=WHITE, fontweight="bold", fontsize=10)
        for i, field in enumerate(fields):
            ax.text(x + 0.15, y + h - 0.75 - i * 0.38, field, fontsize=8.5, color=TEXT)

    _arrow(ax, (9.7, 7.5), (5.0, 5.8), GREEN)
    ax.text(7.8, 6.6, "1:M", fontsize=9, color=GREEN, fontweight="bold")
    _arrow(ax, (6.0, 7.5), (4.8, 5.8), GREEN)
    ax.text(5.2, 6.6, "1:M", fontsize=9, color=GREEN, fontweight="bold")
    _arrow(ax, (9.7, 7.5), (9.3, 5.5), GREEN)
    ax.text(10.2, 6.4, "1:M", fontsize=9, color=GREEN, fontweight="bold")
    _arrow(ax, (6.0, 7.5), (8.8, 5.5), GREEN)
    ax.text(7.6, 6.2, "1:M", fontsize=9, color=GREEN, fontweight="bold")
    _save_fig(ASSETS_DIR / "erd_diagram.png")


def generate_tech_stack_diagram():
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("RecoMart Technology Stack", fontsize=16, fontweight="bold", color=BLUE, pad=16)

    stacks = [
        ("Presentation Layer", BLUE, ["Flet Desktop UI", "MVC Views & Components"]),
        ("Application Layer", "#2E6DA4", ["Python Controllers", "Recommendation Engine", "Business Logic"]),
        ("Data Layer", GREEN_DARK, ["SQLAlchemy ORM", "Pandas / NumPy", "Scikit-Learn"]),
        ("Storage Layer", BLUE_DARK, ["MySQL Database", "Excel Datasets"]),
    ]
    y = 6.2
    for title, color, items in stacks:
        _rounded_box(ax, (1.0, y), 9.0, 1.3, title, color, ec=color, fontsize=11, bold=True)
        ax.text(5.5, y + 0.65, title, ha="center", va="center", color=WHITE, fontsize=11, fontweight="bold")
        item_text = "  •  ".join(items)
        _rounded_box(ax, (1.5, y - 0.9), 8.0, 0.7, item_text, WHITE, ec=BORDER, fontsize=9)
        if y > 2.5:
            _arrow(ax, (5.5, y), (5.5, y - 0.15))
        y -= 2.0

    _rounded_box(ax, (3.5, 0.3), 4.0, 0.8, "Architecture: Model-View-Controller (MVC)", GREEN, ec=GREEN, fontsize=10, bold=True)
    ax.text(5.5, 0.7, "Architecture: Model-View-Controller (MVC)", ha="center", va="center", color=WHITE, fontweight="bold")
    _save_fig(ASSETS_DIR / "tech_stack.png")


def generate_flowchart(filename: str, title: str, steps: list[str]):
    fig, ax = plt.subplots(figsize=(8, 9))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold", color=BLUE, pad=14)

    y = 8.5
    for i, step in enumerate(steps):
        color = BLUE if i % 2 == 0 else GREEN_DARK
        _rounded_box(ax, (1.5, y), 5.0, 0.9, step, color, ec=color, fontsize=10, bold=True)
        ax.text(4.0, y + 0.45, step, ha="center", va="center", color=WHITE, fontweight="bold", fontsize=10)
        if i < len(steps) - 1:
            _arrow(ax, (4.0, y), (4.0, y - 0.35), GREEN if i % 2 == 0 else BLUE)
        y -= 1.5
    _save_fig(ASSETS_DIR / filename)


def generate_purchase_workflow():
    generate_flowchart(
        "purchase_workflow.png",
        "Purchase Management Workflow",
        [
            "Select Customer",
            "Add Products & Quantities",
            "Calculate Totals",
            "Save Transaction",
            "Update Purchase History",
        ],
    )


def generate_analytics_mockup():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("Analytics Dashboard Preview", fontsize=15, fontweight="bold", color=BLUE, pad=12)

    cards = [
        ("Total Products", "3,665", BLUE),
        ("Total Customers", "4,338", GREEN_DARK),
        ("Total Purchases", "387,841", "#2E6DA4"),
        ("Total Sales", "₱8.9M", BLUE_DARK),
    ]
    x = 0.5
    for title, value, color in cards:
        _rounded_box(ax, (x, 4.8), 2.4, 1.6, "", WHITE, ec=color)
        ax.add_patch(FancyBboxPatch((x, 5.85), 2.4, 0.55, boxstyle="square,pad=0", facecolor=color, edgecolor=color))
        ax.text(x + 1.2, 6.12, title, ha="center", va="center", color=WHITE, fontsize=9, fontweight="bold")
        ax.text(x + 1.2, 5.3, value, ha="center", va="center", color=color, fontsize=16, fontweight="bold")
        x += 2.55

    ax.add_patch(FancyBboxPatch((0.5, 0.5), 10.0, 3.8, boxstyle="round,pad=0.02", facecolor=WHITE, edgecolor=BORDER))
    ax.text(5.5, 3.6, "Sales Trend & Category Distribution", ha="center", fontsize=11, fontweight="bold", color=TEXT)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    values = [2.1, 2.8, 3.2, 2.9, 3.6, 4.1]
    bx = [1.2 + i * 1.4 for i in range(6)]
    ax.bar(bx, values, width=0.8, color=[BLUE if i % 2 == 0 else GREEN for i in range(6)], alpha=0.85)
    for i, m in enumerate(months):
        ax.text(bx[i], 0.9, m, ha="center", fontsize=8, color=MUTED)
    _save_fig(ASSETS_DIR / "analytics_mockup.png")


def generate_product_mockup():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("Product Management Module", fontsize=15, fontweight="bold", color=BLUE, pad=12)

    ax.add_patch(FancyBboxPatch((0.3, 0.4), 9.4, 6.0, boxstyle="round,pad=0.02", facecolor=WHITE, edgecolor=BORDER))
    ax.add_patch(FancyBboxPatch((0.3, 5.6), 9.4, 0.8, boxstyle="square,pad=0", facecolor=BLUE, edgecolor=BLUE))
    ax.text(5.0, 6.0, "Products  —  Search | Add | Edit | Delete", ha="center", va="center", color=WHITE, fontweight="bold")

    headers = ["Code", "Name", "Category", "Brand", "Price", "Stock", "Rating"]
    hx = [0.6, 1.5, 3.2, 4.8, 6.0, 7.2, 8.3]
    for h, x in zip(headers, hx):
        ax.text(x, 5.1, h, fontsize=8, fontweight="bold", color=BLUE)
    rows = [
        ("PRD-001", "Wireless Mouse", "Electronics", "LogiTech", "₱899", "120", "4.5"),
        ("PRD-002", "Office Chair", "Furniture", "ErgoPro", "₱4,500", "35", "4.2"),
        ("PRD-003", "USB-C Hub", "Electronics", "Anker", "₱1,299", "80", "4.7"),
    ]
    y = 4.5
    for row in rows:
        for val, x in zip(row, hx):
            ax.text(x, y, val, fontsize=8, color=TEXT)
        y -= 0.7
    _save_fig(ASSETS_DIR / "product_management_mockup.png")


def generate_problem_icons():
    icons_dir = ASSETS_DIR / "icons"
    problems = [
        ("preferences", "Customer\nPreferences", "?", BLUE),
        ("visibility", "Limited\nVisibility", "!", GREEN_DARK),
        ("manual", "Manual\nDecisions", "⚙", BLUE_DARK),
        ("personalized", "No Personalized\nRecommendations", "✕", "#C0392B"),
    ]
    for slug, label, symbol, color in problems:
        fig, ax = plt.subplots(figsize=(2.5, 2.8))
        ax.set_xlim(0, 2.5)
        ax.set_ylim(0, 2.8)
        ax.axis("off")
        circle = plt.Circle((1.25, 1.7), 0.65, color=color, alpha=0.15)
        ax.add_patch(circle)
        ax.add_patch(plt.Circle((1.25, 1.7), 0.65, fill=False, edgecolor=color, linewidth=2))
        ax.text(1.25, 1.7, symbol, ha="center", va="center", fontsize=22, color=color, fontweight="bold")
        ax.text(1.25, 0.55, label, ha="center", va="center", fontsize=9, color=TEXT, fontweight="bold")
        _save_fig(icons_dir / f"problem_{slug}.png", dpi=120)


def generate_all_assets():
    _setup_matplotlib()
    generate_mvc_diagram()
    generate_erd_diagram()
    generate_tech_stack_diagram()
    generate_purchase_workflow()
    generate_analytics_mockup()
    generate_product_mockup()
    generate_problem_icons()
    generate_flowchart(
        "content_based_flowchart.png",
        "Content-Based Filtering Process",
        ["Product Selected", "Feature Extraction", "Similarity Calculation", "Recommended Products"],
    )
    generate_flowchart(
        "collaborative_flowchart.png",
        "Collaborative Filtering Process",
        ["Customer Purchases", "Behavior Analysis", "Similarity Matrix", "Recommendations"],
    )
    shutil.copy2(LOGO_PATH, ASSETS_DIR / "RecoMart_logo.png")


class SlideBuilder:
    def __init__(self, prs: Presentation):
        self.prs = prs
        self.slide_w = prs.slide_width
        self.slide_h = prs.slide_height

    def _blank_slide(self):
        return self.prs.slides.add_slide(self.prs.slide_layouts[6])

    def _add_header_bar(self, slide, title: str):
        bar = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, self.slide_w, Inches(1.05)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = hex_to_rgb(BLUE)
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(10), Inches(0.6))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(WHITE)
        accent = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, Inches(1.05), self.slide_w, Inches(0.06)
        )
        accent.fill.solid()
        accent.fill.fore_color.rgb = hex_to_rgb(GREEN)
        accent.line.fill.background()

    def _add_footer(self, slide, number: int):
        tb = slide.shapes.add_textbox(Inches(11.8), Inches(7.05), Inches(1.2), Inches(0.3))
        p = tb.text_frame.paragraphs[0]
        p.text = str(number)
        p.font.size = Pt(10)
        p.font.color.rgb = hex_to_rgb(MUTED)
        p.alignment = PP_ALIGN.RIGHT

    def _notes(self, slide, text: str):
        slide.notes_slide.notes_text_frame.text = text

    def _bullets(self, slide, items: list[str], left=0.7, top=1.45, width=11.5, size=18):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5.5))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = item
            p.level = 0
            p.font.size = Pt(size)
            p.font.color.rgb = hex_to_rgb(TEXT)
            p.space_after = Pt(10)

    def title_slide(self):
        slide = self._blank_slide()
        bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, self.slide_w, self.slide_h)
        bg.fill.solid()
        bg.fill.fore_color.rgb = hex_to_rgb(BG)
        bg.line.fill.background()

        band = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, self.slide_w, Inches(0.12))
        band.fill.solid()
        band.fill.fore_color.rgb = hex_to_rgb(GREEN)
        band.line.fill.background()

        if LOGO_PATH.exists():
            slide.shapes.add_picture(str(LOGO_PATH), Inches(4.9), Inches(0.55), width=Inches(3.5))

        tb = slide.shapes.add_textbox(Inches(0.8), Inches(2.5), Inches(11.7), Inches(1.2))
        p = tb.text_frame.paragraphs[0]
        p.text = "RecoMart"
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(BLUE)
        p.alignment = PP_ALIGN.CENTER

        sub = tb.text_frame.add_paragraph()
        sub.text = "Retail Product Recommendation System"
        sub.font.size = Pt(22)
        sub.font.color.rgb = hex_to_rgb(GREEN_DARK)
        sub.alignment = PP_ALIGN.CENTER
        sub.space_before = Pt(6)

        info = slide.shapes.add_textbox(Inches(2.5), Inches(4.2), Inches(8.3), Inches(2.5))
        tf = info.text_frame
        for line in [
            "Presented by: [Your Name]",
            "Institution: [School Name]",
            "Course: [Course Name]",
        ]:
            p = tf.paragraphs[0] if line == "Presented by: [Your Name]" else tf.add_paragraph()
            p.text = line
            p.font.size = Pt(16)
            p.font.color.rgb = hex_to_rgb(TEXT)
            p.alignment = PP_ALIGN.CENTER
            p.space_after = Pt(8)

        self._notes(
            slide,
            "Welcome the panel. Introduce RecoMart as a capstone project combining retail "
            "management with intelligent product recommendations.",
        )
        self._add_footer(slide, 1)

    def content_slide(self, number: int, title: str, bullets: list[str] | None = None, image: str | None = None, notes: str = ""):
        slide = self._blank_slide()
        bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, self.slide_w, self.slide_h)
        bg.fill.solid()
        bg.fill.fore_color.rgb = hex_to_rgb(BG)
        bg.line.fill.background()
        self._add_header_bar(slide, title)

        if bullets:
            self._bullets(slide, bullets, width=6.2 if image else 11.5)
        if image:
            img_path = ASSETS_DIR / image
            if img_path.exists():
                slide.shapes.add_picture(str(img_path), Inches(6.8), Inches(1.5), width=Inches(6.0))
        if notes:
            self._notes(slide, notes)
        self._add_footer(slide, number)
        return slide

    def problem_slide(self, number: int):
        slide = self.content_slide(
            number,
            "Problem Statement",
            bullets=[
                "Retail businesses struggle to identify evolving customer preferences.",
                "Many products receive limited visibility despite strong potential.",
                "Managers rely on manual, time-consuming decision-making.",
                "Customers lack personalized product recommendations.",
            ],
            notes="Emphasize the gap between available purchase data and actionable insights.",
        )
        icons = ["problem_preferences.png", "problem_visibility.png", "problem_manual.png", "problem_personalized.png"]
        x_positions = [7.0, 9.0, 7.0, 9.0]
        y_positions = [1.6, 1.6, 4.0, 4.0]
        for icon, x, y in zip(icons, x_positions, y_positions):
            path = ASSETS_DIR / "icons" / icon
            if path.exists():
                slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(1.8))

    def comparison_slide(self, number: int):
        slide = self._blank_slide()
        bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, self.slide_w, self.slide_h)
        bg.fill.solid()
        bg.fill.fore_color.rgb = hex_to_rgb(BG)
        bg.line.fill.background()
        self._add_header_bar(slide, "Algorithm Comparison")

        cols = [
            ("Content-Based Filtering", BLUE, ["Works with new users", "Strong product similarity", "No cold-start for items"], ["Less personalized", "Limited serendipity"]),
            ("Collaborative Filtering", GREEN_DARK, ["Highly personalized", "Learns from behavior", "Discovers hidden patterns"], ["Requires transaction history", "Cold-start for new users"]),
        ]
        x = 0.55
        for title, color, pros, cons in cols:
            card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.5), Inches(6.0), Inches(5.2))
            card.fill.solid()
            card.fill.fore_color.rgb = hex_to_rgb(WHITE)
            card.line.color.rgb = hex_to_rgb(color)

            hdr = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(1.5), Inches(6.0), Inches(0.65))
            hdr.fill.solid()
            hdr.fill.fore_color.rgb = hex_to_rgb(color)
            hdr.line.fill.background()
            ht = slide.shapes.add_textbox(Inches(x), Inches(1.58), Inches(6.0), Inches(0.5))
            hp = ht.text_frame.paragraphs[0]
            hp.text = title
            hp.font.size = Pt(14)
            hp.font.bold = True
            hp.font.color.rgb = hex_to_rgb(WHITE)
            hp.alignment = PP_ALIGN.CENTER

            body = slide.shapes.add_textbox(Inches(x + 0.25), Inches(2.35), Inches(5.5), Inches(4.0))
            tf = body.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = "Advantages"
            p.font.bold = True
            p.font.size = Pt(13)
            p.font.color.rgb = hex_to_rgb(color)
            for item in pros:
                bp = tf.add_paragraph()
                bp.text = f"• {item}"
                bp.font.size = Pt(12)
                bp.font.color.rgb = hex_to_rgb(TEXT)
            cp = tf.add_paragraph()
            cp.text = "Limitations"
            cp.font.bold = True
            cp.font.size = Pt(13)
            cp.font.color.rgb = hex_to_rgb(color)
            cp.space_before = Pt(12)
            for item in cons:
                lp = tf.add_paragraph()
                lp.text = f"• {item}"
                lp.font.size = Pt(12)
                lp.font.color.rgb = hex_to_rgb(TEXT)
            x += 6.35

        self._notes(slide, "Highlight that RecoMart implements both algorithms and allows side-by-side comparison.")
        self._add_footer(slide, number)

    def thank_you_slide(self, number: int):
        slide = self._blank_slide()
        bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, self.slide_w, self.slide_h)
        bg.fill.solid()
        bg.fill.fore_color.rgb = hex_to_rgb(BLUE_DARK)
        bg.line.fill.background()

        if LOGO_PATH.exists():
            slide.shapes.add_picture(str(LOGO_PATH), Inches(5.15), Inches(1.2), width=Inches(3.0))

        tb = slide.shapes.add_textbox(Inches(1), Inches(4.0), Inches(11.3), Inches(2.0))
        for i, (text, size) in enumerate([("Thank You", 40), ("Questions & Answers", 22)]):
            p = tb.text_frame.paragraphs[0] if i == 0 else tb.text_frame.add_paragraph()
            p.text = text
            p.font.size = Pt(size)
            p.font.bold = i == 0
            p.font.color.rgb = hex_to_rgb(WHITE)
            p.alignment = PP_ALIGN.CENTER
            if i == 1:
                p.space_before = Pt(10)

        line = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(5.5), Inches(5.8), Inches(2.3), Inches(0.08))
        line.fill.solid()
        line.fill.fore_color.rgb = hex_to_rgb(GREEN)
        line.line.fill.background()

        self._notes(slide, "Thank the panel and invite questions about methodology, results, and future work.")
        self._add_footer(slide, number)


def build_presentation():
    generate_all_assets()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    b = SlideBuilder(prs)

    b.title_slide()
    b.content_slide(
        2,
        "Project Overview",
        [
            "RecoMart is a Flet-based Retail Product Recommendation System.",
            "Assists businesses in managing products, customers, and purchases.",
            "Generates intelligent recommendations using Content-Based and Collaborative Filtering.",
            "Provides analytics and algorithm comparison for data-driven retail decisions.",
        ],
        notes="Set context: desktop retail management app with ML-powered recommendations.",
    )
    b.problem_slide(3)
    b.content_slide(
        4,
        "Objectives",
        [
            "General Objective: Develop an integrated retail system with intelligent product recommendations.",
            "Manage products, customers, and purchases in a centralized platform.",
            "Generate personalized recommendations using multiple algorithms.",
            "Analyze retail trends through dashboards and reports.",
            "Compare Content-Based and Collaborative Filtering performance.",
        ],
    )
    b.content_slide(
        5,
        "System Scope",
        [
            "Users: Administrator (secure login and full system access).",
            "Modules: Login, Dashboard, Products, Customers, Purchases.",
            "Modules: Recommendations, Analytics, Algorithm Comparison, Dataset Management.",
            "Scope covers retail data management, recommendation generation, and reporting.",
        ],
    )
    b.content_slide(6, "Technology Stack", image="tech_stack.png", notes="Walk through each layer of the stack.")
    b.content_slide(7, "System Architecture", image="mvc_architecture.png", notes="Explain MVC separation and data flow.")
    b.content_slide(8, "Database Design", image="erd_diagram.png", notes="Describe entities and 1:M relationships.")
    b.content_slide(
        9,
        "Product Management Module",
        [
            "Add, edit, and delete product records.",
            "Search and filter products by code, name, or category.",
            "Manage inventory with stock quantity tracking.",
            "Store category, brand, price, and rating attributes.",
        ],
        image="product_management_mockup.png",
    )
    b.content_slide(
        10,
        "Customer Management Module",
        [
            "Add and update customer profiles.",
            "Delete customer records when needed.",
            "View detailed customer information and contact data.",
            "Link customers to purchases and recommendations.",
        ],
    )
    b.content_slide(
        11,
        "Purchase Management Module",
        [
            "Record customer purchases with invoice numbers.",
            "Track transaction quantities, prices, and totals.",
            "Maintain complete purchase history for analytics.",
            "Support recommendation engine with behavioral data.",
        ],
        image="purchase_workflow.png",
    )
    b.content_slide(
        12,
        "Recommendation Engine",
        [
            "Content-Based Filtering: recommends similar products by attributes.",
            "Collaborative Filtering: recommends based on similar user behavior.",
            "Both algorithms powered by Scikit-Learn and Pandas.",
            "Results stored and displayed with confidence scores.",
        ],
    )
    b.content_slide(
        13,
        "Content-Based Filtering",
        [
            "Uses product features: Category, Brand, and Rating.",
            "Builds a feature vector for each product.",
            "Computes cosine similarity between products.",
            "Returns top-N most similar items to the selected product.",
        ],
        image="content_based_flowchart.png",
    )
    b.content_slide(
        14,
        "Collaborative Filtering",
        [
            "Uses purchase history and customer behavior patterns.",
            "Builds a user-item interaction matrix.",
            "Identifies similar users via similarity metrics.",
            "Recommends products purchased by similar customers.",
        ],
        image="collaborative_flowchart.png",
    )
    b.content_slide(
        15,
        "Analytics Dashboard",
        [
            "Displays total products, customers, purchases, and sales.",
            "Visualizes retail trends and category performance.",
            "Supports data-driven business decisions.",
            "Updates dynamically from the MySQL database.",
        ],
        image="analytics_mockup.png",
    )
    b.comparison_slide(16)
    b.content_slide(
        17,
        "System Benefits",
        [
            "Better customer experience through personalized suggestions.",
            "Increased product visibility for underperforming items.",
            "Data-driven decisions backed by analytics dashboards.",
            "Improved sales opportunities via targeted recommendations.",
            "Faster management processes with integrated modules.",
        ],
    )
    b.content_slide(
        18,
        "Future Enhancements",
        [
            "Real-time recommendation updates as purchases occur.",
            "Mobile application for on-the-go retail management.",
            "AI-powered sales prediction and demand forecasting.",
            "Multi-store support for chain retailers.",
            "Customer self-service portal for browsing recommendations.",
        ],
    )
    b.content_slide(
        19,
        "Conclusion",
        [
            "RecoMart successfully integrates retail management and intelligent recommendations.",
            "The system improves decision-making for administrators.",
            "Dual algorithms provide flexibility and comparative insight.",
            "The MVC architecture ensures maintainability and scalability.",
        ],
        notes="Summarize achievements and readiness for deployment or further research.",
    )
    b.thank_you_slide(20)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Created: {OUTPUT_PPTX}")
    print(f"Assets:  {ASSETS_DIR}")


if __name__ == "__main__":
    build_presentation()
