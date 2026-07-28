#!/usr/bin/env python3
"""
plot_phase_transition.py -- reproduces Figure 5 (CDI capacity across 11 systems)
and the CDI/H(V) vs TPR phase transition (Experiment 1).

Usage:
    python plot_phase_transition.py                        # Fig 5: capacity bounds
    python plot_phase_transition.py --exp1 exp1_data.csv  # phase transition
    python plot_phase_transition.py --cdimap               # CDI capacity map

Requires: matplotlib, numpy
    pip install matplotlib numpy
"""
import argparse
import math
import sys
import numpy as np

# Print unicode labels correctly on any console (e.g. Windows cp1252).
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    HAS_MPL = True
except ImportError:
    HAS_MPL = False
    print("[warn] matplotlib not available -- printing numeric tables only")

from cdi_compute import SYSTEMS, H_V, cdi_capacity, POC_BASELINE, POC_MITIGATED


# ---------------------------------------------------------------------------
# Figure 5: CDI capacity bounds (best/worst) across 11 systems
# ---------------------------------------------------------------------------

def plot_capacity_bounds(outfile="fig_cdi_bounds.pdf"):
    names = list(SYSTEMS)
    best  = [cdi_capacity([SYSTEMS[n]], j=0) for n in names]
    worst = [cdi_capacity([SYSTEMS[n]], j=3) for n in names]

    print("\n--- Figure 5 data (capacity bounds) ---")
    for n, b, w in zip(names, best, worst):
        print(f"  {n:<14}  best={b:.4f}  worst={w:.4f}")

    if not HAS_MPL:
        return

    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    y = np.arange(len(names))
    ax.barh(y + 0.2, best,  0.4, label="Best-case",  color="#4472C4")
    ax.barh(y - 0.2, worst, 0.4, label="Worst-case", color="#ED7D31", alpha=0.85)
    ax.axvline(H_V, color="red", linestyle="--", linewidth=1.2,
               label=f"H(V) = {H_V} b")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.set_xlabel(r"$C^{\mathrm{CDI}}$ (bits)", fontsize=9)
    ax.set_title("CDI capacity bounds across 11 IDS systems", fontsize=10)
    ax.legend(fontsize=8, loc="lower right")
    ax.set_xlim(0, max(best) * 1.15 + 0.5)
    plt.tight_layout()
    plt.savefig(outfile, dpi=150)
    print(f"[saved] {outfile}")


# ---------------------------------------------------------------------------
# Experiment 1: CDI/H(V) vs TPR phase transition
# ---------------------------------------------------------------------------

EXP1_DATA = [
    # CDI/H(V), TPR(%), FNR(%), SD
    (1.50, 99, 1,  0.8),
    (1.20, 92, 8,  1.4),
    (1.00, 60, 40, 2.9),
    (0.80, 20, 80, 2.1),
    (0.50,  0, 100, 0.3),
]


def plot_phase_transition(data=None, outfile="fig_phase_transition.pdf"):
    if data is None:
        data = EXP1_DATA

    ratios = [d[0] for d in data]
    tprs   = [d[1] for d in data]
    sds    = [d[3] for d in data]

    print("\n--- Experiment 1 phase transition ---")
    print(f"{'CDI/H(V)':>10}  {'TPR%':>6}  {'±SD':>5}")
    for r, t, s in zip(ratios, tprs, sds):
        marker = "  ← BLIND" if t == 0 else ("  ← threshold" if abs(r - 1.0) < 0.05 else "")
        print(f"{r:>10.2f}  {t:>6}  {s:>5.1f}{marker}")

    if not HAS_MPL:
        return

    fig, ax = plt.subplots(figsize=(5.5, 3.5))
    ax.axvspan(0, 1.0, alpha=0.07, color="red")
    ax.axvspan(1.0, max(ratios) + 0.1, alpha=0.07, color="green")
    ax.axvline(1.0, color="red", linestyle="--", linewidth=1.0, label=r"$C^{\mathrm{CDI}}/H(V)=1$")
    ax.errorbar(ratios, tprs, yerr=sds, fmt="o-", color="#2F5597",
                capsize=4, linewidth=1.5, markersize=6, label="TPR (Exp. 1, N=10)")
    ax.text(0.5, 5, "BLIND", color="red",   fontsize=9, ha="center")
    ax.text(1.3, 5, "DETECTABLE", color="green", fontsize=9, ha="center")
    ax.set_xlabel(r"$C^{\mathrm{CDI}}/H(V)$", fontsize=10)
    ax.set_ylabel("True Positive Rate (%)", fontsize=10)
    ax.set_title("Phase transition: CDI threshold vs. detection rate", fontsize=10)
    ax.set_ylim(-5, 110)
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(outfile, dpi=150)
    print(f"[saved] {outfile}")


# ---------------------------------------------------------------------------
# CDI capacity map (matches paper appendix figure)
# ---------------------------------------------------------------------------

def plot_cdi_map(outfile="fig_cdimap.pdf"):
    m_vals = np.linspace(0, 1, 200)

    Gamma = 0.052
    xi    = 0.15

    baseline   = lambda m: max(0, (1-Gamma) * (0.95 * m * 12.5 - xi))
    post_lm    = lambda m: max(0, (1-Gamma) * (0.12 * m * 12.5 - xi))
    mitigated  = lambda m: max(0, (1-Gamma) * (0.99 * m * 15.2 - xi))

    b = [baseline(m)  for m in m_vals]
    p = [post_lm(m)   for m in m_vals]
    g = [mitigated(m) for m in m_vals]

    print("\n--- CDI capacity map samples ---")
    for mv in [0.1, 0.5, 1.0]:
        print(f"  m={mv:.1f}: baseline={baseline(mv):.2f}  "
              f"post-LM={post_lm(mv):.2f}  mitigated={mitigated(mv):.2f}")

    if not HAS_MPL:
        return

    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    ax.fill_between([0, 1], [0, 0],   [H_V, H_V], alpha=0.05, color="red")
    ax.fill_between([0, 1], [H_V, H_V], [18, 18], alpha=0.05, color="green")
    ax.axhline(H_V, color="black", linestyle="--", linewidth=0.9,
               label=f"H(V) = {H_V} b")
    ax.plot(m_vals, b, color="#2F5597", linewidth=1.8,
            label=r"Baseline ($\theta=0.95$, $\rho=12.5$b)")
    ax.plot(m_vals, p, color="#C00000", linewidth=1.8, linestyle="--",
            label=r"Post-$\tau_{\mathrm{LM}}$ ($\theta=0.12$)")
    ax.plot(m_vals, g, color="#375623", linewidth=1.8, linestyle="dotted",
            label=r"G1-G4 ($\theta=0.99$, $\rho=15.2$b)")
    ax.set_xlabel("Mirror enable ratio $m$", fontsize=10)
    ax.set_ylabel(r"$C^{\mathrm{CDI}}$ (bits)", fontsize=10)
    ax.set_ylim(0, 17)
    ax.text(0.15, H_V - 1.5, "BLIND",     color="red",   fontsize=8)
    ax.text(0.15, H_V + 0.5, "DETECTABLE", color="green", fontsize=8)
    ax.legend(fontsize=7, loc="upper left")
    plt.tight_layout()
    plt.savefig(outfile, dpi=150)
    print(f"[saved] {outfile}")


# ---------------------------------------------------------------------------
# Load Experiment 1 CSV (CDI/H(V), TPR)
# ---------------------------------------------------------------------------

def load_exp1_csv(path):
    import csv
    data = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append((float(row["cdi_ratio"]), float(row["tpr"]),
                         float(row.get("fnr", 100 - float(row["tpr"]))),
                         float(row.get("sd", 0))))
    return data


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Reproduce CDI figures (Fig 5 capacity bounds, Fig 7 phase transition, capacity map)")
    parser.add_argument("--exp1",   metavar="CSV",
                        help="Experiment 1 CSV with columns: cdi_ratio,tpr[,fnr,sd]")
    parser.add_argument("--cdimap", action="store_true",
                        help="Plot CDI capacity map")
    parser.add_argument("--all",    action="store_true",
                        help="Generate all figures")
    args = parser.parse_args()

    if args.exp1:
        data = load_exp1_csv(args.exp1)
        plot_phase_transition(data)
    elif args.all or not any([args.exp1, args.cdimap]):
        plot_capacity_bounds()
        plot_phase_transition()
        plot_cdi_map()
    elif args.cdimap:
        plot_cdi_map()


if __name__ == "__main__":
    main()
