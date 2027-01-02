# -*- coding: utf-8 -*-
"""Complete MedGenome_edit.pptx: replace corrupted slide-2 image, add charts to
slides 3 and 10-14, fix slide 13 revenue unit, keep summaries <= 50 words."""
import io
import os
import shutil
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

DECK = r"D:\case study\MedGenome_edit.pptx"
CHART = r"D:\case study\med_analytics\outputs\charts"
CRN = CHART + r"\CRN"
EXEC = CHART + r"\Executive"

def img_size(path):
    with Image.open(path) as im:
        return im.size

def add_pic(slide, path, left, top, width):
    w, h = img_size(path)
    height = width * h / w
    return slide.shapes.add_picture(path, Inches(left), Inches(top), width=Inches(width), height=Inches(height))

def clear_pictures(slide):
    for sh in list(slide.shapes):
        if sh.shape_type == 13:
            sh._element.getparent().remove(sh._element)

def clear_body_placeholder(slide):
    for sh in list(slide.shapes):
        if sh.is_placeholder:
            from pptx.enum.shapes import PP_PLACEHOLDER
            if sh.placeholder_format.type == PP_PLACEHOLDER.BODY:
                sh._element.getparent().remove(sh._element)

def set_text(slide, left, top, width, height, text, size=12, bold=False, color=None):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.text = text
    for run in p.runs:
        run.font.size = Pt(size)
        run.font.bold = bold
        if color is not None:
            run.font.color.rgb = color
    return tb

prs = Presentation(DECK)
assert len(prs.slides) == 14, len(prs.slides)

# Slide 2: replace corrupted image (1389x220713) with the fixed 1650x1100 chart
s2 = prs.slides[1]
clear_pictures(s2)
add_pic(s2, EXEC + r"\exec_summary_kpi.png", 6.55, 1.50, 6.10)

# Slide 3: monthly revenue + YoY
s3 = prs.slides[2]
clear_body_placeholder(s3)
add_pic(s3, CHART + r"\annual_revenue_through_oct.png", 1.53, 1.78, 10.28)
set_text(s3, 0.92, 6.50, 11.50, 0.80,
        "Monthly revenue rose from Rs 18.9 Cr (Apr-25) to Rs 26.1 Cr (Oct-26). Every FY26-27 month grew double-digit YoY, "
        "with Oct-26 up 24.0% and Sep-26 up 18.0%. Nov-26 is excluded as a partial month.",
        size=12)

# Slide 10: FY26-27 channels by samples
s10 = prs.slides[9]
clear_body_placeholder(s10)
add_pic(s10, CRN + r"\crn_by_sales_type_channel_unique_samples_fy2627.png", 1.18, 1.71, 10.97)

# Slide 11: CRN matched vs orphaned
s11 = prs.slides[10]
clear_body_placeholder(s11)
add_pic(s11, CRN + r"\crn_leakage_matched_vs_orphaned.png", 2.88, 1.50, 7.57)
set_text(s11, 0.92, 6.85, 11.50, 0.50,
        "4,386 CRNs split into 4,130 matched and 256 orphaned. Orphaned cases carry the leakage and cluster in a handful "
        "of customers. The chart shows the matched/orphaned split; use it to target recovery and follow-up.",
        size=12)

# Slide 12: CRN data sanity
s12 = prs.slides[11]
clear_body_placeholder(s12)
add_pic(s12, CRN + r"\crn_data_sanity_match_status.png", 2.56, 1.68, 8.21)
set_text(s12, 0.92, 6.55, 11.50, 0.75,
        "812 credit notes (18.5%, Rs 50.1 L) couldn't be fully matched by Sample ID and Customer Code, indicating leakage: "
        "193 matched Sample ID only, 363 Customer Code only, 256 orphaned. Only 3,574 CRNs (81.5%) were fully traceable; "
        "partial matches need cleanup.",
        size=12)

# Slide 13: customer acquisition (fix Rs 4,378 Cr -> Rs 438 Cr)
s13 = prs.slides[12]
clear_body_placeholder(s13)
add_pic(s13, CRN + r"\customer_acquisition_new_vs_recurring_v2.png", 0.92, 1.80, 11.50)
set_text(s13, 1.35, 6.52, 10.93, 0.75,
        "Every customer's first transaction counts as new (3,877 rows / Rs 23.7 L); all later transactions are recurring "
        "(1.36M rows / Rs 438 Cr). New customers are a small revenue share because their first purchase is small, while "
        "repeat transactions dominate.",
        size=12)

# Slide 14: orphaned CRN pendency by customer
s14 = prs.slides[13]
clear_body_placeholder(s14)
add_pic(s14, CRN + r"\crn_orphaned_by_pendency.png", 1.94, 1.49, 9.46)
set_text(s14, 0.92, 6.83, 11.50, 0.50,
        "256 orphaned CRNs across 19 customers, unmatched to sales. Sankalp Varanasi leads at Rs 3.25L across 42 samples "
        "with 18-month pendency, followed by Jain Nursing (Rs 2.14L) and Arogyam Bangalore (Rs 2.01L). "
        "Longest pendency: 18 months (Apr-2025 CRNs).",
        size=12)

prs.save(DECK)
print("Saved", DECK, os.path.getsize(DECK))

# Verification
prs2 = Presentation(DECK)
print("slides", len(prs2.slides))
for i, s in enumerate(prs2.slides, 1):
    for sh in s.shapes:
        if sh.shape_type == 13:
            im = Image.open(io.BytesIO(sh.image.blob))
            print(f"slide {i} picture {im.size} bytes {len(sh.image.blob)}")
            assert im.size[0] * im.size[1] < 20_000_000, f"oversized image on slide {i}"
print("OK: all embedded pictures sane")