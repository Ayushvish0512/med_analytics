# -*- coding: utf-8 -*-
"""Add missing brief charts to MedGenome.pptx, retitle, add <=50-word summaries, rearrange."""
import os
import shutil
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

SRC = r"C:\Users\ayush\OneDrive\Documents\MedGenome.pptx"
TMP = r"D:\case study\MedGenome_edit.pptx"
CHART = r"D:\case study\med_analytics\outputs\charts\Executive"

# Work on a local copy first (OneDrive file can be locked)
shutil.copyfile(SRC, TMP)
prs = Presentation(TMP)
SW, SH = prs.slide_width, prs.slide_height

def add_slide(title, img, summary, layout_idx=5):
    """layout 5 = Title Only. Add title, picture, and a summary text box."""
    s = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    # Title
    tit = s.shapes.title
    tit.text = title
    for p in tit.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(34)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
    # Picture
    if img and os.path.exists(img):
        # fit within content area
        max_w = Inches(11.5)
        max_h = Inches(5.4)
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(img) as im:
            iw, ih = im.size
        ar = iw / ih
        w = max_w
        h = Emu(int(w / ar))
        if h > max_h:
            h = max_h
            w = Emu(int(h * ar))
        left = int((SW - w) / 2)
        top = Inches(1.3)
        s.shapes.add_picture(img, left, top, width=w, height=h)
    # Summary
    tb = s.shapes.add_textbox(Inches(0.6), Inches(6.9), Inches(12.3), Inches(1.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = summary
    r.font.size = Pt(14)
    r.font.italic = True
    return s

def reorder(order):
    """order: list of slide indexes (1-based) in desired final order."""
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    for el in list(slides):
        xml_slides.remove(el)
    for i in order:
        xml_slides.append(slides[i - 1])

# ---------- Slide 1: retitle ----------
s1 = prs.slides[0]
for sh in s1.shapes:
    if sh.has_text_frame:
        if sh.text_frame.text.strip() == 'MedGenome':
            sh.text_frame.text = 'MedGenome Sales Performance Dashboard'
        elif sh.text_frame.text.strip() == 'Inside Analytics':
            sh.text_frame.text = 'FY 25-26 vs FY 26-27 (to 15-Nov-26)  |  CEO/CBO Review'

# ---------- Add new slides ----------
new = []
new.append(add_slide(
    'Executive Summary — MTD / QTD / YTD vs Target',
    os.path.join(CHART, 'exec_summary_kpi.png'),
    'FY26-27 YTD (Apr-Oct) revenue is Rs 16,909 L against target; QTD (Oct + 50% Nov) is Rs 3,778 L; '
    'MTD (1-15 Nov) is Rs 1,171 L. YTD tests total 498,142. Region bars show actual vs target, '
    'and the panel at right gives daily Nov-26 revenue across the 15 days available.'))
new.append(add_slide(
    'State Performance vs Target — FY 26-27 to date',
    os.path.join(CHART, 'state_performance.png'),
    'Karnataka (1.46x), Tamil Nadu (1.57x) and AP/TS (1.41x) lead against target, while Chandigarh '
    'is closest to parity at 1.03x. CRN and RUO are excluded, so these are pure billing sales. '
    'Use this to prioritise state-level recovery and resourcing.'))
new.append(add_slide(
    'ZBM Performance vs Target — FY 26-27 to date',
    os.path.join(CHART, 'zbm_performance.png'),
    'Ramesh V (1.57x), Rajesh (1.57x), Ishaan S (1.48x) and Jithin (1.48x) are the strongest ZBMs, '
    'while Dhaval is lowest at 1.24x. Targets are rolled up from the BDM file; actuals come from '
    'cleaned sales. This supports ZBM-level accountability and coaching.'))
new.append(add_slide(
    'BDM & HOD Performance vs Target',
    os.path.join(CHART, 'bdm_hod_zbm_performance.png'),
    'Top BDMs and HODs are shown against rolled-up BDM targets. Several BDMs exceed 1.2x, while a '
    'tail sits below target. Pair this with the state and ZBM slides to allocate resources to the '
    'weakest owners and protect the strongest performers.'))
new.append(add_slide(
    'Segment & ASP / Top Tests',
    os.path.join(CHART, 'segment_asp_tests.png'),
    'Revenue by segment and the top 10 tests with ASP are shown. CRN and RUO are excluded. '
    'High-ASP tests drive value even at lower volume, so mix and pricing decisions should weigh '
    'both revenue per test and test count.'))
new.append(add_slide(
    'Customer Concentration & Gained/Lost',
    os.path.join(CHART, 'customer_concentration_gained_lost.png'),
    'Top-20 customer Pareto shows cumulative share, while the right panel gives new-customer revenue '
    'and lost-customer counts by month. Revenue is diversified, but monitoring new vs lost customers '
    'each month protects growth and flags churn early.'))
new.append(add_slide(
    'Daily Run Rate — Nov-26 (1-15 Nov) and 30-Day Projection',
    os.path.join(CHART, 'daily_run_rate_nov26.png'),
    'Daily revenue for the 15 days available is plotted against the November target run-rate and a '
    '30-day projection. Nov-26 is partial, so the projection is an estimate, not a forecast. '
    'Use it to judge whether the current pace supports the full-month target.'))

# ---------- Rearrange ----------
# Final order (1-based current indexes before adding): we will rebuild from scratch order.
# Current after adds: original 1-9, then 7 new slides appended (indexes 10-16).
order = [
    1,      # Title (retitled)
    10,     # Exec Summary
    2,      # Monthly revenue + YoY
    11,     # State performance
    12,     # ZBM performance
    13,     # BDM & HOD performance
    14,     # Segment & ASP
    15,     # Customer concentration
    16,     # Daily run rate
    3,      # Sales channels by samples
    4,      # CRN volume & leakage
    5,      # Data sanity
    6,      # Customer acquisition
    7,      # Orphaned CRN pendency
]
# Drop old slides 8 (empty) and 9 (text dump) by not including them
reorder(order)

prs.save(TMP)
print('Saved edited deck:', TMP, 'slides:', len(prs.slides))
