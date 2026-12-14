#!/usr/bin/env python3
"""
Lung Regional Deposition Modeling
Simplified first-order deposition simulation for nasal spray / inhaled particles.
Links particle size (from MDRS) to regional deposition rates.
Generates plots, statistical summaries, and a PDF report.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import os

os.makedirs("/workspace/artifacts/deposition_figures", exist_ok=True)
os.makedirs("/tmp/deposition", exist_ok=True)

np.random.seed(42)

# ============================================================================
# 1. Model parameters
# ============================================================================
time = np.linspace(0, 60, 200)  # seconds

# Base rate constants (1/s) — larger particles deposit faster in upper airways
# Scale rates with particle size (D50 from previous MDRS work)
base_rates = {
    "upper": 0.05,
    "bronchi": 0.02,
    "alveoli": 0.01
}

# Particle size scenarios (D50 µm from MDRS)
scenarios = {
    "Reference": {"d50": 5.20, "color": "#1f77b4"},
    "Test_Equivalent": {"d50": 5.39, "color": "#2ca02c"},
    "Test_NonEquivalent": {"d50": 7.06, "color": "#d62728"}
}

def scale_rates(d50, base):
    """Larger particles → higher upper/bronchial deposition, lower alveolar."""
    size_factor = d50 / 5.2
    return {
        "upper": base["upper"] * (size_factor ** 1.6),
        "bronchi": base["bronchi"] * (size_factor ** 1.2),
        "alveoli": base["alveoli"] * (size_factor ** -0.6)  # smaller particles reach deeper
    }

# ============================================================================
# 2. Simulate deposition for each scenario
# ============================================================================
results = {}
for name, info in scenarios.items():
    rates = scale_rates(info["d50"], base_rates)
    dep = {}
    for region, k in rates.items():
        # First-order deposition: fraction deposited = 1 - exp(-k*t)
        dep[region] = 1 - np.exp(-k * time)
    # Total deposited (simple sum, capped conceptually)
    dep["total"] = np.minimum(1.0, dep["upper"] + dep["bronchi"] + dep["alveoli"])
    results[name] = {"rates": rates, "dep": dep, "d50": info["d50"], "color": info["color"]}

# ============================================================================
# 3. Generate multiple simulated "lots" for statistical analysis
# ============================================================================
n_lots = 6
lot_summary = []
for name, info in scenarios.items():
    rates = scale_rates(info["d50"], base_rates)
    for lot in range(1, n_lots + 1):
        # Add small lot-to-lot variability
        noise = 1 + np.random.normal(0, 0.04)
        row = {"Scenario": name, "Lot": lot, "D50": info["d50"]}
        for region, k in rates.items():
            final_dep = (1 - np.exp(-k * 60)) * noise
            row[f"{region}_final"] = np.clip(final_dep, 0, 1)
        row["total_final"] = min(1.0, row["upper_final"] + row["bronchi_final"] + row["alveoli_final"])
        lot_summary.append(row)

lot_df = pd.DataFrame(lot_summary)
lot_df.to_csv("/workspace/artifacts/deposition_lot_summary.csv", index=False)

# Statistical comparison (Test vs Reference) on final alveolar deposition
ref_alv = lot_df[lot_df.Scenario == "Reference"]["alveoli_final"]
eq_alv = lot_df[lot_df.Scenario == "Test_Equivalent"]["alveoli_final"]
neq_alv = lot_df[lot_df.Scenario == "Test_NonEquivalent"]["alveoli_final"]

def welch_ratio_ci(test, ref, alpha=0.10):
    """90% CI on ratio of means (approximate on original scale)."""
    m_t, m_r = test.mean(), ref.mean()
    se = np.sqrt(test.var(ddof=1)/len(test) + ref.var(ddof=1)/len(ref))
    # Approximate CI on difference then convert (simple illustration)
    z = stats.norm.ppf(1 - alpha/2)
    diff_ci = (m_t - m_r - z*se, m_t - m_r + z*se)
    ratio = m_t / m_r * 100
    # Rough ratio CI via delta method
    se_ratio = ratio * np.sqrt((test.std(ddof=1)/m_t)**2 / len(test) + (ref.std(ddof=1)/m_r)**2 / len(ref))
    ratio_ci = (ratio - z * se_ratio, ratio + z * se_ratio)
    return ratio, ratio_ci

ratio_eq, ci_eq = welch_ratio_ci(eq_alv, ref_alv)
ratio_neq, ci_neq = welch_ratio_ci(neq_alv, ref_alv)

stats_summary = pd.DataFrame({
    "Comparison": ["Equivalent vs Reference", "Non-Equivalent vs Reference"],
    "Alveolar Dep. Ratio (%)": [ratio_eq, ratio_neq],
    "90% CI Lower": [ci_eq[0], ci_neq[0]],
    "90% CI Upper": [ci_eq[1], ci_neq[1]]
})
stats_summary.to_csv("/workspace/artifacts/deposition_stats.csv", index=False)

print("Lot-level summary:")
print(lot_df.groupby("Scenario")[["upper_final", "bronchi_final", "alveoli_final", "total_final"]].mean().round(3))
print("\nAlveolar deposition ratios (Test/Reference):")
print(stats_summary.round(1))

# ============================================================================
# 4. Plots
# ============================================================================
plt.style.use("seaborn-v0_8-whitegrid")

# Figure 1: Regional deposition over time (Reference)
fig1, ax = plt.subplots(figsize=(8, 5))
ref = results["Reference"]
ax.plot(time, ref["dep"]["upper"], "r-", lw=2.5, label="Upper airways")
ax.plot(time, ref["dep"]["bronchi"], "b-", lw=2.5, label="Bronchi")
ax.plot(time, ref["dep"]["alveoli"], "g-", lw=2.5, label="Alveoli")
ax.set_xlabel("Time (seconds)", fontsize=12)
ax.set_ylabel("Fraction deposited", fontsize=12)
ax.set_title("Regional Deposition Over Time\n(Reference product, first-order model)", fontsize=13)
ax.legend()
ax.set_ylim(0, 1.05)
ax.grid(True, alpha=0.3)
fig1.tight_layout()
fig1.savefig("/workspace/artifacts/deposition_figures/fig1_regional_time.png", dpi=200)
fig1.savefig("/tmp/deposition/fig1.png", dpi=200)
plt.close()

# Figure 2: Final regional deposition by scenario
fig2, ax = plt.subplots(figsize=(8, 5))
regions = ["upper", "bronchi", "alveoli"]
x = np.arange(len(regions))
width = 0.25
for i, (name, info) in enumerate(scenarios.items()):
    finals = [results[name]["dep"][r][-1] for r in regions]
    ax.bar(x + i*width, finals, width, label=name.replace("_", " "), color=info["color"], alpha=0.85)
ax.set_xticks(x + width)
ax.set_xticklabels(["Upper Airways", "Bronchi", "Alveoli"])
ax.set_ylabel("Final fraction deposited (t=60 s)", fontsize=12)
ax.set_title("Effect of Particle Size on Regional Deposition", fontsize=13)
ax.legend()
ax.set_ylim(0, 1.05)
fig2.tight_layout()
fig2.savefig("/workspace/artifacts/deposition_figures/fig2_regional_bars.png", dpi=200)
fig2.savefig("/tmp/deposition/fig2.png", dpi=200)
plt.close()

# Figure 3: Alveolar deposition by lot (box/scatter)
fig3, ax = plt.subplots(figsize=(7, 5))
data_box = [ref_alv, eq_alv, neq_alv]
bp = ax.boxplot(data_box, labels=["Reference", "Test\nEquivalent", "Test\nNon-Equivalent"],
                patch_artist=True, widths=0.6)
colors_box = ["#1f77b4", "#2ca02c", "#d62728"]
for patch, c in zip(bp["boxes"], colors_box):
    patch.set_facecolor(c)
    patch.set_alpha(0.7)
ax.set_ylabel("Final alveolar fraction deposited", fontsize=12)
ax.set_title("Lot-to-Lot Variability in Alveolar Deposition", fontsize=13)
ax.grid(True, axis="y", alpha=0.3)
fig3.tight_layout()
fig3.savefig("/workspace/artifacts/deposition_figures/fig3_alveolar_lots.png", dpi=200)
fig3.savefig("/tmp/deposition/fig3.png", dpi=200)
plt.close()

print("Figures saved.")

# ============================================================================
# 5. PDF Report
# ============================================================================
doc = SimpleDocTemplate(
    "/workspace/artifacts/Lung_Regional_Deposition_Report.pdf",
    pagesize=letter,
    rightMargin=0.7*inch, leftMargin=0.7*inch,
    topMargin=0.7*inch, bottomMargin=0.7*inch
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CenterTitle", parent=styles["Title"], alignment=TA_CENTER, fontSize=16, spaceAfter=10))
styles.add(ParagraphStyle(name="H1", parent=styles["Heading1"], fontSize=14, spaceBefore=14, spaceAfter=6, textColor=HexColor("#1F4E79")))
styles.add(ParagraphStyle(name="H2", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4, textColor=HexColor("#2E75B6")))
styles.add(ParagraphStyle(name="Just", parent=styles["Normal"], alignment=TA_JUSTIFY, spaceAfter=8, leading=13))
styles.add(ParagraphStyle(name="Cap", parent=styles["Normal"], fontSize=9, alignment=TA_CENTER, textColor=colors.grey, spaceBefore=3, spaceAfter=10))

story = []

story.append(Paragraph("Lung Regional Deposition Modeling", styles["CenterTitle"]))
story.append(Paragraph("Simplified First-Order Simulation Linked to MDRS Particle Size", styles["H2"]))
story.append(Spacer(1, 0.15*inch))
story.append(Paragraph("<i>Demonstration using synthetic data. Not a validated regulatory or clinical model.</i>", styles["Normal"]))
story.append(Spacer(1, 0.25*inch))

story.append(Paragraph("1. Overview", styles["H1"]))
story.append(Paragraph(
    "Regional deposition of inhaled particles in the lung is a key determinant of local efficacy and safety for nasal sprays and pulmonary products. "
    "This report implements a simplified first-order kinetic model that simulates the fraction of inhaled drug deposited in the upper airways, bronchi, and alveoli over time. "
    "Deposition rate constants are scaled by particle size (D50 from prior MDRS analysis) so that larger particles preferentially deposit in the upper airways while smaller particles reach the alveolar region.",
    styles["Just"]
))

story.append(Paragraph("2. Methods", styles["H1"]))
story.append(Paragraph("2.1 First-Order Deposition Model", styles["H2"]))
story.append(Paragraph(
    "For each lung region the deposited fraction is modeled as: \( F(t) = 1 - e^{-kt} \), where \( k \) is the region-specific rate constant (s⁻¹). "
    "This is a simple exponential approach to a maximum deposited fraction of 1.0. Total deposition is the sum of the three regional fractions (capped at 1).",
    styles["Just"]
))
story.append(Paragraph("2.2 Particle-Size Dependence", styles["H2"]))
story.append(Paragraph(
    "Rate constants are scaled from base values according to the MDRS D50 of each formulation. Larger particles increase upper-airway and bronchial rates and reduce alveolar rates, reflecting well-known aerodynamic behavior.",
    styles["Just"]
))

# Rate table
rate_data = [["Scenario", "D50 (µm)", "k_upper", "k_bronchi", "k_alveoli"]]
for name in scenarios:
    r = results[name]["rates"]
    rate_data.append([name.replace("_", " "), f"{results[name]['d50']:.2f}",
                      f"{r['upper']:.4f}", f"{r['bronchi']:.4f}", f"{r['alveoli']:.4f}"])
rt = Table(rate_data, colWidths=[1.6*inch, 1*inch, 1.1*inch, 1.1*inch, 1.1*inch])
rt.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), HexColor("#1F4E79")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, HexColor("#F2F2F2")])
]))
story.append(rt)
story.append(Paragraph("Table 1. Scaled deposition rate constants (s⁻¹) for each scenario.", styles["Cap"]))

story.append(Paragraph("2.3 Statistical Analysis", styles["H2"]))
story.append(Paragraph(
    "Six simulated lots were generated per scenario with small random variability. Final alveolar deposition fractions were compared between Test and Reference using the ratio of means and an approximate 90% confidence interval (Welch-style standard error).",
    styles["Just"]
))

story.append(Paragraph("3. Results", styles["H1"]))
story.append(Image("/tmp/deposition/fig1.png", width=6*inch, height=3.75*inch))
story.append(Paragraph("Figure 1. Time course of regional deposition for the Reference product.", styles["Cap"]))

story.append(Image("/tmp/deposition/fig2.png", width=6*inch, height=3.75*inch))
story.append(Paragraph("Figure 2. Final regional deposition fractions at t = 60 s. Larger particles (Non-Equivalent) deposit more in the upper airways and less in the alveoli.", styles["Cap"]))

story.append(Image("/tmp/deposition/fig3.png", width=5.5*inch, height=3.9*inch))
story.append(Paragraph("Figure 3. Lot-to-lot variability in final alveolar deposition.", styles["Cap"]))

# Stats table
st_data = [["Comparison", "Alveolar Ratio (%)", "90% CI"]]
for _, row in stats_summary.iterrows():
    st_data.append([row["Comparison"], f"{row['Alveolar Dep. Ratio (%)']:.1f}",
                    f"{row['90% CI Lower']:.1f} – {row['90% CI Upper']:.1f}"])
st = Table(st_data, colWidths=[2.8*inch, 1.6*inch, 1.8*inch])
st.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), HexColor("#1F4E79")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, HexColor("#F2F2F2")])
]))
story.append(st)
story.append(Paragraph("Table 2. Ratio of final alveolar deposition (Test / Reference) with approximate 90% CI.", styles["Cap"]))

story.append(Paragraph("4. Discussion", styles["H1"]))
story.append(Paragraph(
    "The simplified model reproduces the expected qualitative behavior: increasing particle size (as measured by MDRS D50) shifts deposition from the alveolar region toward the upper airways. "
    "In the Equivalent scenario alveolar deposition remains close to the Reference; in the Non-Equivalent scenario it is substantially reduced. "
    "This demonstrates how MDRS particle-size differences can be translated into predicted differences in regional lung deposition.",
    styles["Just"]
))
story.append(Paragraph(
    "Limitations include the first-order assumption, lack of breathing pattern, aerodynamic diameter distribution, and impaction/sedimentation/diffusion mechanisms. "
    "Real regulatory or clinical deposition modeling typically uses more sophisticated tools (e.g., ICRP models, CFD, or cascade impactor data). "
    "The present implementation is intended as a transparent, reproducible illustration that can be extended with experimental deposition or aerodynamic data.",
    styles["Just"]
))

story.append(Paragraph("5. Conclusion", styles["H1"]))
story.append(Paragraph(
    "A complete Python implementation of regional lung deposition simulation has been provided, linked to MDRS particle-size scenarios, with plots, lot-level statistics, and a comparative ratio analysis. "
    "The dual-scenario design again shows that the workflow can both confirm similarity (Equivalent) and detect meaningful differences (Non-Equivalent).",
    styles["Just"]
))

story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("<i>All results are from synthetic data generated for demonstration purposes.</i>", styles["Normal"]))

doc.build(story)
print("PDF report generated: /workspace/artifacts/Lung_Regional_Deposition_Report.pdf")
print("Analysis complete.")
