# Lung Regional Deposition Modeling

Python simulation of regional lung deposition linked to Morphologically Directed Raman Spectroscopy (MDRS) particle size data, with statistical comparison of equivalent and non-equivalent formulations.

---

## Overview

This project investigates how particle size influences regional drug deposition within the respiratory tract. Using MDRS-derived particle-size measurements, a simplified first-order deposition model predicts deposition in three key regions:

- Upper Airways
- Bronchial Region
- Alveolar Region

The workflow evaluates formulation performance by comparing equivalent and non-equivalent particle-size distributions and quantifying their impact on pulmonary drug delivery.

---

## Objectives

- Simulate regional lung deposition from MDRS particle-size measurements.
- Compare equivalent and non-equivalent formulations.
- Estimate deposition in upper airway, bronchial, and alveolar regions.
- Evaluate lot-to-lot variability.
- Generate statistical summaries and confidence intervals.
- Visualize deposition trends using publication-quality figures.

---

## Repository Structure

```text
lung-regional-deposition-modeling/
│
├── lung_regional_deposition.py
├── Lung_Regional_Deposition_Report.pdf
├── deposition_lot_summary.csv
├── deposition_stats.csv
│
├── fig1_regional_time.png
├── fig2_regional_bars.png
├── fig3_alveolar_lots.png
│
└── README.md
```

---

## Scientific Background

Particle size plays a critical role in determining where inhaled drug particles deposit within the respiratory tract.

In general:

- Larger particles tend to deposit in the upper airways.
- Intermediate particles preferentially deposit in the bronchial region.
- Smaller particles have a greater probability of reaching the alveoli.

Understanding these relationships is important for:

- Inhalation product development
- Aerosol science
- Pulmonary drug delivery
- Bioequivalence assessment
- Regulatory submissions

---

## Methodology

### 1. MDRS Particle Size Data

Particle-size measurements are represented by median particle diameter (D50).

Example formulations may represent:

- Equivalent products
- Non-equivalent products

### 2. Regional Deposition Modeling

The model applies simplified first-order deposition functions to estimate deposition probability in:

#### Upper Airways

Deposition influenced by inertial impaction of larger particles.

#### Bronchial Region

Deposition influenced by sedimentation and intermediate-sized particles.

#### Alveolar Region

Deposition favored by smaller particles capable of deep lung penetration.

### 3. Statistical Analysis

The workflow calculates:

- Mean deposition
- Standard deviation
- Lot-to-lot variability
- Confidence intervals

### 4. Visualization

The project automatically generates graphical outputs showing:

- Deposition over time
- Regional deposition comparisons
- Alveolar variability between lots

---

## Outputs

### Technical Report

- Lung_Regional_Deposition_Report.pdf

### Statistical Data

- deposition_stats.csv
- deposition_lot_summary.csv

### Figures

- fig1_regional_time.png
- fig2_regional_bars.png
- fig3_alveolar_lots.png

---

## Technologies Used

- Python
- NumPy
- Pandas
- SciPy
- Matplotlib

---

## Applications

This project demonstrates practical applications in:

- Pulmonary Drug Delivery
- Aerosol Science
- Inhalation Product Development
- Pharmaceutical Research
- Formulation Assessment
- Scientific Computing
- Data Analysis and Visualization

---

## Skills Demonstrated

- Python Programming
- Simulation Development
- Mathematical Modeling
- Statistical Analysis
- Scientific Visualization
- Pharmaceutical Science
- Aerosol Deposition Modeling
- MDRS Data Interpretation
- Reproducible Research

---

## Running the Project

Clone the repository:

```bash
git clone https://github.com/yourusername/lung-regional-deposition-modeling.git
cd lung-regional-deposition-modeling
```

Install dependencies:

```bash
pip install numpy pandas scipy matplotlib
```

Run the simulation:

```bash
python lung_regional_deposition.py
```

---

## Results

The simulation demonstrates how particle-size differences influence drug deposition throughout the respiratory tract. The analysis highlights the importance of particle-size control in inhalation products and illustrates how MDRS measurements can be integrated into predictive deposition models.

---

## Author

**Yhoni David Hilton-Shomron**

Analytical Chemistry | Pharmaceutical Science | Aerosol Science | Scientific Computing

---

## License

This project is licensed under the MIT License.
