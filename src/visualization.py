"""Publication-quality figures (300 DPI) in the deck palette."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from .data_loader import PROCESSED_DIR, PROJECT_ROOT, load_pivot

FIG = PROJECT_ROOT / "results" / "figures"
MET = PROJECT_ROOT / "results" / "metrics"

NAVY, TEAL, GREEN = "#0F2537", "#0D9488", "#10B981"
SLATE, GREY, LIGHT, BG = "#5B7A99", "#94A3B8", "#E2E8F0", "#FFFFFF"
AMBER = "#D97706"  # used sparingly for "hidden / missing" only

LABEL = {
    "baseline_linear": "Baseline: linear interpolation",
    "ghadiri_dtw_kmeans": "Ghadiri et al. 2024: DTW-K-means clusters",
    "ghadiri_kshape": "Ghadiri et al. 2024: k-Shape clusters",
    "kocyigit_mi_mlp": "Koçyiğit et al. 2025: top-1 MI + MLP",
    "improved_mnr_trc": "Proposed: multi-neighbour + residual correction",
    "ablation_spatial_only": "Ablation: multi-neighbour without correction",
}
SHORT = {"baseline_linear": "Linear interp.", "ghadiri_dtw_kmeans": "DTW clusters (Ghadiri)",
         "ghadiri_kshape": "k-Shape clusters (Ghadiri)", "kocyigit_mi_mlp": "MI + MLP (Koçyiğit)",
         "improved_mnr_trc": "Proposed (MNR-TRC)", "ablation_spatial_only": "Without residual correction"}
COLOR = {"baseline_linear": GREY, "ghadiri_dtw_kmeans": NAVY, "ghadiri_kshape": "#334155",
         "kocyigit_mi_mlp": SLATE, "improved_mnr_trc": TEAL, "ablation_spatial_only": GREEN}
MAIN = ["baseline_linear", "ghadiri_dtw_kmeans", "kocyigit_mi_mlp", "improved_mnr_trc"]
PATTERN_NAME = {"mcar": "Isolated random hours (MCAR)", "block": "Bursts (6–72 h)",
              "outage": "Single-sensor outage"}


def _style():
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
        "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#CBD5E1",
        "axes.labelcolor": NAVY, "xtick.color": NAVY, "ytick.color": NAVY, "axes.titleweight": "bold",
        "axes.titlecolor": NAVY, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True, "grid.color": "#EEF2F6", "grid.linewidth": 0.8, "legend.frameon": False,
    })


def _save(fig, name):
    p = FIG / name
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return p


def _dates(ax):
    loc = mdates.AutoDateLocator(minticks=4, maxticks=8)
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))


# ------------------------------------------------------------------ data figures
def fig_original_sensors(df):
    fig, ax = plt.subplots(figsize=(11, 4.6))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("nt", [NAVY, SLATE, TEAL, GREEN])
    for i, c in enumerate(df.columns):
        ax.plot(df.index, df[c], lw=1.0, color=cmap(i / (df.shape[1] - 1)), alpha=0.9, label=c)
    ax.set_ylabel("Volumetric soil water content (VWC, %)")
    ax.set_title("SIMPaCT: 13 soil-moisture sensors, Bicentennial Park (Sydney), hourly data")
    _dates(ax)
    ax.legend(ncol=7, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    ax.text(1.0, 1.01, "Source: Koçyiğit et al. (2025), Zenodo 10.5281/zenodo.16811020",
            transform=ax.transAxes, ha="right", fontsize=7, color=GREY)
    return _save(fig, "01_original_sensors.png")


def _load_mask(tag):
    return pd.read_csv(PROCESSED_DIR / f"mask_{tag}.csv", index_col=0, parse_dates=True).astype(bool)


def fig_missing_mask(df, sensor="SENS0021"):
    cases = [("mcar_20_42", "MCAR: 20% of hours hidden at random"),
             ("block_20_42", "Bursts: 20% hidden in 6–72 h gaps"),
             ("outage_30_42_SENS0021", "Outage: sensor offline for 30% of the period")]
    fig, axes = plt.subplots(3, 1, figsize=(11, 7.2), sharex=True)
    for ax, (tag, title) in zip(axes, cases):
        m = _load_mask(tag)[sensor]
        s = df[sensor]
        ax.plot(s.index, s.where(~m), color=TEAL, lw=1.1, label="Observed reading")
        ax.scatter(s.index[m], s[m], s=3, color=AMBER, label="Hidden reading (ground truth)", zorder=3)
        ax.set_title(title, fontsize=10, loc="left")
        ax.set_ylabel("VWC (%)")
    axes[0].legend(loc="upper right", fontsize=8, markerscale=3)
    _dates(axes[-1])
    fig.suptitle(f"Simulated missing-data scenarios: sensor {sensor}, seed 42",
                 color=NAVY, fontweight="bold", y=1.0)
    fig.tight_layout()
    return _save(fig, "02_missing_data_mask.png")


def _recon(tag, method):
    return pd.read_csv(PROCESSED_DIR / f"recon_{tag}_{method}.csv", index_col=0, parse_dates=True)


def fig_reconstructed(df):
    fig, axes = plt.subplots(2, 1, figsize=(11, 7.4))
    # panel A: extended outage
    tag, sensor = "outage_30_42_SENS0021", "SENS0021"
    m = _load_mask(tag)[sensor]
    idx = np.flatnonzero(m.values)
    lo, hi = max(idx[0] - 72, 0), min(idx[-1] + 72, len(df) - 1)
    win = df.index[lo:hi]
    ax = axes[0]
    ax.axvspan(df.index[idx[0]], df.index[idx[-1]], color=LIGHT, alpha=0.7, lw=0, label="Hidden period")
    ax.plot(win, df[sensor].loc[win], color="black", lw=1.6, ls="--", label="True value (hidden)")
    for meth in MAIN:
        r = _recon(tag, meth)[sensor].where(m)
        mae = float((r[m] - df[sensor][m]).abs().mean())
        ax.plot(win, r.loc[win], color=COLOR[meth], lw=1.4 if meth != "improved_mnr_trc" else 2.0,
                label=f"{SHORT[meth]}, MAE {mae:.2f}")
    ax.set_title(f"A. Outage of {sensor} (30% of the period, seed 42)", loc="left", fontsize=10)
    ax.set_ylabel("VWC (%)"); _dates(ax)
    ax.legend(ncol=3, fontsize=7.8, loc="upper left")
    # panel B: burst gaps, zoom on a 10-day window of the sensor with most hidden points in window
    tag = "block_20_42"
    mk = _load_mask(tag)
    sensor = "SENS0012"
    start = df.index[600]; end = df.index[840]
    w = (df.index >= start) & (df.index < end)
    ax = axes[1]
    mm = mk[sensor].values & w
    for blk in np.split(np.flatnonzero(mm), np.flatnonzero(np.diff(np.flatnonzero(mm)) > 1) + 1):
        if len(blk):
            ax.axvspan(df.index[blk[0]], df.index[blk[-1]], color=LIGHT, alpha=0.8, lw=0)
    ax.plot(df.index[w], df[sensor][w], color="black", lw=1.5, ls="--", label="True value")
    for meth in MAIN:
        r = _recon(tag, meth)[sensor].where(mk[sensor])
        hid = mk[sensor].values & w
        mae = float((r[hid] - df[sensor][hid]).abs().mean())
        ax.plot(df.index[w], r[w], color=COLOR[meth], lw=1.4 if meth != "improved_mnr_trc" else 2.0,
                label=f"{SHORT[meth]}, MAE {mae:.2f}")
    ax.set_title(f"B. Bursts on {sensor} (20% hidden, 10-day zoom, seed 42)", loc="left", fontsize=10)
    ax.set_ylabel("VWC (%)"); _dates(ax)
    ax.legend(ncol=3, fontsize=7.8, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    fig.suptitle("True and reconstructed values (scored only in the shaded areas)",
                 color=NAVY, fontweight="bold", y=1.0)
    fig.tight_layout()
    return _save(fig, "03_reconstructed_curves.png")


def _bars_by_rate(summ, metric, fname, ylabel, title):
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), sharey=False)
    w = 0.2
    for ax, pat in zip(axes, ["mcar", "block", "outage"]):
        s = summ[(summ.pattern == pat) & (summ.rate > 0)]
        rates = sorted(s.rate.unique())
        x = np.arange(len(rates))
        for i, meth in enumerate(MAIN):
            r = s[s.method == meth].set_index("rate").loc[rates]
            ax.bar(x + (i - 1.5) * w, r[f"{metric}_mean"], w, yerr=r[f"{metric}_std"], color=COLOR[meth],
                   capsize=2, error_kw={"lw": 0.8, "ecolor": "#475569"}, label=SHORT[meth])
            for xi, v, e in zip(x + (i - 1.5) * w, r[f"{metric}_mean"], r[f"{metric}_std"].fillna(0)):
                ax.text(xi, v + e, f"{v:.2f}", ha="center", va="bottom", fontsize=6.2, color=NAVY)
        ax.set_xticks(x, [f"{int(r*100)}%" for r in rates])
        ax.set_title(PATTERN_NAME[pat], fontsize=9.5)
        ax.set_xlabel("Missing rate")
        ax.margins(y=0.18)
    axes[0].set_ylabel(ylabel)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=4, loc="lower center", bbox_to_anchor=(0.5, -0.07), fontsize=8.5)
    fig.suptitle(title, color=NAVY, fontweight="bold")
    fig.text(0.99, -0.1, "Mean ± standard deviation over 3 seeds (42, 123, 456), hidden positions only",
             ha="right", fontsize=7, color=GREY)
    fig.tight_layout()
    return _save(fig, fname)


def fig_pattern_comparison(summ, rate=0.20):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
    pats = ["mcar", "block", "outage"]
    w = 0.2
    for ax, metric, yl in zip(axes, ["mae", "rmse"], ["MAE (VWC, %)", "RMSE (VWC, %)"]):
        x = np.arange(3)
        for i, meth in enumerate(MAIN):
            r = summ[(summ.rate == rate) & (summ.method == meth)].set_index("pattern").loc[pats]
            ax.bar(x + (i - 1.5) * w, r[f"{metric}_mean"], w, yerr=r[f"{metric}_std"], color=COLOR[meth],
                   capsize=2, error_kw={"lw": 0.8}, label=SHORT[meth])
        ax.set_xticks(x, ["Isolated hours\n(MCAR)", "Bursts\n(6–72 h)", "Single-sensor\noutage"])
        ax.set_ylabel(yl)
        ax.set_title(f"{metric.upper()} at {int(rate*100)}% missing readings", fontsize=10)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=4, loc="lower center", bbox_to_anchor=(0.5, -0.08), fontsize=8.5)
    fig.suptitle("Error by type of missing data", color=NAVY, fontweight="bold")
    fig.tight_layout()
    return _save(fig, "06_pattern_comparison.png")


# -------------------------------------------------------------------- diagrams
def _box(ax, x, y, w, h, text, fc, ec=None, tc="white", fs=9, bold=False, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec or fc, lw=1.4, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True)


def _arrow(ax, x1, y1, x2, y2, color=NAVY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=color, lw=1.3))


def _canvas(w=12, h=6.2):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
    return fig, ax


def fig_architecture():
    fig, ax = _canvas()
    # conceptual layer
    ax.add_patch(FancyBboxPatch((0.2, 4.15), 11.6, 1.75, boxstyle="round,pad=0.02,rounding_size=0.1",
                                fc="#F8FAFC", ec=GREY, ls="--", lw=1.2))
    ax.text(0.4, 5.65, "CONCEPTUAL IoT LAYER (not implemented, SIMPaCT context)", color=SLATE, fontsize=8.5, fontweight="bold")
    concept = ["Soil-moisture\nsensors (VWC)", "LoRaWAN /\nmesh network", "IoT platform\n(ingestion, storage)",
               "Forecast model\n& irrigation commands"]
    for i, t in enumerate(concept):
        x = 0.5 + i * 2.9
        _box(ax, x, 4.35, 2.3, 1.05, t, fc="white", ec=GREY, tc=NAVY, fs=8.5, ls="--")
        if i < 3:
            _arrow(ax, x + 2.3, 4.87, x + 2.9, 4.87, GREY)
    # implemented layer
    ax.add_patch(FancyBboxPatch((0.2, 0.2), 11.6, 3.6, boxstyle="round,pad=0.02,rounding_size=0.1",
                                fc="#F0FDFA", ec=TEAL, lw=1.4))
    ax.text(0.4, 3.52, "IMPLEMENTED PYTHON MODULES (src/)", color=TEAL, fontsize=8.5, fontweight="bold")
    _box(ax, 0.5, 2.2, 2.0, 1.0, "SIMPaCT dataset\n(Zenodo)\n13 sensors, hourly", NAVY, fs=8)
    _box(ax, 3.0, 2.2, 2.0, 1.0, "data_loader.py\npreprocessing.py", NAVY, fs=8.5)
    _box(ax, 5.5, 2.2, 2.0, 1.0, "missing_data.py\nMCAR · bursts · outage", NAVY, fs=8.5)
    _box(ax, 8.0, 2.75, 3.5, 0.6, "baseline.py: linear interpolation", SLATE, fs=8.2)
    _box(ax, 8.0, 2.05, 3.5, 0.6, "original_method.py: Ghadiri / Koçyiğit", SLATE, fs=8.2)
    _box(ax, 8.0, 1.35, 3.5, 0.6, "improved_method.py: MNR-TRC", TEAL, fs=8.2, bold=True)
    _box(ax, 3.0, 0.45, 2.6, 0.75, "evaluation.py\nMAE · RMSE · R² (hidden cells)", NAVY, fs=8)
    _box(ax, 0.5, 0.45, 2.0, 0.75, "visualization.py\nfigures", NAVY, fs=8)
    _box(ax, 6.1, 0.45, 2.6, 0.75, "run_experiments.py\n(orchestration, seeds)", GREEN, fs=8)
    _arrow(ax, 2.5, 2.7, 3.0, 2.7); _arrow(ax, 5.0, 2.7, 5.5, 2.7)
    for y in (3.05, 2.35, 1.65):
        _arrow(ax, 7.5, 2.7, 8.0, y)
    _arrow(ax, 8.0, 1.5, 5.6, 1.0); _arrow(ax, 3.0, 0.82, 2.5, 0.82); _arrow(ax, 6.1, 0.82, 5.6, 0.82)
    _arrow(ax, 1.5, 4.35, 1.5, 3.2, GREY)
    ax.text(1.6, 3.85, "published CSV export", fontsize=7.5, color=GREY)
    ax.set_title("System architecture: conceptual IoT infrastructure and implemented modules",
                 color=NAVY, fontweight="bold", fontsize=12)
    return _save(fig, "07_architecture_diagram.png")


def fig_workflow():
    fig, ax = plt.subplots(figsize=(13, 3.6))
    ax.set_xlim(0, 13); ax.set_ylim(0, 3.6); ax.axis("off")
    steps = [("1. Dataset", "SIMPaCT\n13 sensors\n1,528 h", NAVY),
             ("2. Preprocessing", "hourly grid\nquality checks", NAVY),
             ("3. Simulation", "10/20/30% masks\n3 types · 3 seeds", NAVY),
             ("4. Methods", "linear · clusters\nMI+MLP · proposed", SLATE),
             ("5. Evaluation", "MAE · RMSE · R²\non hidden cells", NAVY),
             ("6. Forecast", "kNN +24 h\n(downstream)", NAVY),
             ("7. Results", "CSV · figures\nanalysis", TEAL)]
    w, gap = 1.6, 0.25
    for i, (t, d, c) in enumerate(steps):
        x = 0.2 + i * (w + gap)
        _box(ax, x, 1.0, w, 1.6, "", c)
        ax.text(x + w / 2, 2.25, t, ha="center", color="white", fontsize=8.2, fontweight="bold")
        ax.text(x + w / 2, 1.6, d, ha="center", va="center", color="white", fontsize=7.8)
        if i < len(steps) - 1:
            _arrow(ax, x + w, 1.8, x + w + gap, 1.8)
    ax.text(6.5, 0.45, "Same masks and seeds for all methods  •  no hidden value used for training",
            ha="center", fontsize=8.5, color=TEAL, fontweight="bold")
    ax.set_title("End-to-end experimental workflow", color=NAVY, fontweight="bold", fontsize=12)
    return _save(fig, "08_workflow_diagram.png")


def fig_before_after():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax in axes:
        ax.set_xlim(0, 6); ax.set_ylim(0, 5.2); ax.axis("off")
    a, b = axes
    a.set_title("BEFORE: original methods", color=NAVY, fontweight="bold")
    _box(a, 0.2, 3.7, 2.6, 0.9, "Ghadiri 2024:\nDTW / k-Shape clusters", NAVY, fs=10)
    _box(a, 0.2, 2.4, 2.6, 0.9, "Raw mean of the\nother members", SLATE, fs=10)
    _arrow(a, 1.5, 3.7, 1.5, 3.3)
    _box(a, 3.2, 3.7, 2.6, 0.9, "Koçyiğit 2025:\n1 neighbour (top-1 MI)", NAVY, fs=10)
    _box(a, 3.2, 2.4, 2.6, 0.9, "MLP 1×10 ReLU\nneighbour → target", SLATE, fs=10)
    _arrow(a, 4.5, 3.7, 4.5, 3.3)
    _box(a, 0.2, 0.3, 5.6, 1.6,
         "Observed limitations\n• different absolute levels (11% vs 37% VWC) → biased mean\n"
         "• depends on one neighbour (fails if it is missing too)\n"
         "• ignores the sensor's own readings just before/after the gap", "#FEF3C7", tc=NAVY, fs=9.5)
    b.set_title("AFTER: proposed method (MNR-TRC)", color=TEAL, fontweight="bold")
    _box(b, 0.2, 3.9, 5.6, 0.8, "① Rank neighbours by mutual information → top 8 sensors", TEAL, fs=10)
    _box(b, 0.2, 2.85, 5.6, 0.8, "② Multi-neighbour ridge regression S(t) (learns offset and scale)", TEAL, fs=10)
    _box(b, 0.2, 1.8, 5.6, 0.8, "③ Residual e = y − S at the gap edges → interpolated across the gap", GREEN, fs=10)
    _box(b, 0.2, 0.5, 5.6, 1.0, "ŷ(t) = S(t) + e_interp(t)\nseveral neighbours · anchored on the sensor’s own readings", NAVY, fs=10.5, bold=True)
    for y1, y2 in ((3.9, 3.65), (2.85, 2.6), (1.8, 1.5)):
        _arrow(b, 3.0, y1, 3.0, y2)
    fig.suptitle("Proposed improvement: from cluster mean or single neighbour to corrected multi-neighbour regression",
                 color=NAVY, fontweight="bold")
    fig.tight_layout()
    return _save(fig, "09_before_after_improvement.png")


def make_all():
    _style()
    FIG.mkdir(parents=True, exist_ok=True)
    df = load_pivot()
    summ = pd.read_csv(MET / "summary_metrics.csv")
    out = [fig_original_sensors(df), fig_missing_mask(df), fig_reconstructed(df),
           _bars_by_rate(summ, "mae", "04_mae_comparison.png", "MAE (VWC, %)", "MAE by missing rate"),
           _bars_by_rate(summ, "rmse", "05_rmse_comparison.png", "RMSE (VWC, %)", "RMSE by missing rate"),
           fig_pattern_comparison(summ), fig_architecture(), fig_workflow(), fig_before_after()]
    for p in out:
        print("figure:", p, p.stat().st_size, "bytes")
    return out


if __name__ == "__main__":
    make_all()
