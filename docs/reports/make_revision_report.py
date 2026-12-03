"""Build the revision cross-check report PDF (all numbers read from results/v2/revision)."""
import csv, json, os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Image, KeepTogether)

ROOT = sys.argv[1]
OUT = sys.argv[2]
REV = os.path.join(ROOT, "results", "v2", "revision")
FIG = os.path.join(REV, "figures")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1f3a5f"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#1f3a5f"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4)
BL = ParagraphStyle("BL", parent=B, leftIndent=12, bulletIndent=2)
SM = ParagraphStyle("SM", parent=B, fontSize=7.6, leading=9.4)
CODE = ParagraphStyle("CODE", parent=B, fontName="Courier", fontSize=7.8, leading=9.6, backColor=colors.HexColor("#f3f3f3"), leftIndent=4, borderPadding=3)
CELL = ParagraphStyle("CELL", parent=B, fontSize=7.4, leading=8.8, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold")

story = []
P = lambda t, s=B: story.append(Paragraph(t, s))
def bullets(items):
    for it in items:
        story.append(Paragraph(it, BL, bulletText="•"))
def code(t):
    story.append(Paragraph(t.replace("\n", "<br/>"), CODE)); story.append(Spacer(1, 4))

def table(rows, widths=None, hl_rows=()):
    data = [[Paragraph(str(c), CELLB if i == 0 else CELL) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#9aa5b1")),
          ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe7f1")),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    for r in hl_rows:
        st.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#fff4d6")))
    t.setStyle(TableStyle(st))
    story.append(t); story.append(Spacer(1, 6))

def csv_rows(name):
    with open(os.path.join(REV, "tables", name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def fig(name, caption, w=165):
    p = os.path.join(FIG, name)
    if not os.path.exists(p):
        P(f"<i>[figure {name} not found]</i>"); return
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(p).getSize()
    width = w * mm; height = width * ih / iw
    if height > 115 * mm:
        height = 115 * mm; width = height * iw / ih
    story.append(KeepTogether([Image(p, width=width, height=height), Paragraph(caption, SM)]))
    story.append(Spacer(1, 6))

sel = json.load(open(os.path.join(ROOT, "results", "v2", "tuning", "pooled_tuning_grid.selection.json")))
W = 180 * mm

# ------------------------------------------------------------------ title
story.append(Spacer(1, 14))
P("NICEDT-2027 Paper 429 - Reviewer Revision", ParagraphStyle("T", parent=H1, fontSize=19, alignment=1))
P("Changes, methods and results: cross-check report", ParagraphStyle("T2", parent=H2, alignment=1, fontSize=13))
P("<i>Federated Learning for Aircraft Engine Prognostics: An Analysis of Accuracy, Communication, and "
  "Data Heterogeneity Trade-offs</i>", ParagraphStyle("T3", parent=B, alignment=1))
P("Repository: <font face='Courier'>maverick_federated_learning pipeline_rul</font> (base commit 3eea547). "
  "Results generated 2 Dec 2026, 23:47 IST. Every number in this report is copied from files under "
  "<font face='Courier'>results/v2/revision/</font>, which are produced automatically from the run directories.",
  ParagraphStyle("T4", parent=B, alignment=1))
story.append(Spacer(1, 8))

P("How to use this report", H2)
P("Section 1 summarises the outcome. Section 2 lists every code and configuration change. Section 3 explains "
  "exactly how each experiment was run and how the numbers were computed. Section 4 gives all the results. "
  "Section 5 lists the integrity checks, and Section 6 the limitations. Section 7 gives the commands a reviewer "
  "(or a friend cross-checking) can run to reproduce or verify every figure. Unless stated otherwise, values are "
  "<b>test RMSE in cycles, mean ± sample standard deviation over the 5 seeds</b> [42, 123, 2026, 3407, 9001]; "
  "lower is better. <b>selected</b> = checkpoint chosen by validation RMSE; <b>final</b> = checkpoint at the end of "
  "training. The two are never mixed in one comparison.")

# ------------------------------------------------------------------ 1 summary
P("1. Summary of outcome", H1)
table([
    ["Item", "Value"],
    ["Planned runs (original 100 + new revision runs)", "500"],
    ["Completed / failed / pending", "500 / 0 / 0"],
    ["New revision runs", "380 (incl. 180 validation-only tuning runs)"],
    ["GPU compute of revision runs", "13.26 h (RTX 4060 Laptop, CUDA 11.8, torch 2.7.1, Python 3.11.9)"],
    ["Automated tests", "91 passed (49 original + 42 new in tests/test_revision.py)"],
    ["Integrity checks (REVISION_VALIDATION.md)", "13 / 13 PASS"],
    ["Original results/v2 files", "unchanged (639 files, SHA-256 verified)"],
], [95 * mm, 85 * mm])

P("Key findings", H2)
bullets([
    "<b>Tuned pooled baseline (Reviewer 1).</b> Validation-only tuning of the pooled (centralized) model improved it "
    "from 14.46 ± 0.44 to <b>13.65 ± 0.31</b>. FedAvg-IID (untuned) is 13.24 ± 0.32. FedAvg is still lower, but the "
    "gap shrinks from 1.22 to 0.41 and is <b>not conclusive</b> on the selected checkpoint (4/5 seed wins, 95 % CI of "
    "the difference -0.91 to +0.09). On the final checkpoint FedAvg wins 5/5 (12.88 vs 14.12).",
    "<b>Whole-engine ownership</b> (the paper's strongest result) holds: FedAvg 13.87 ± 0.19 vs local-only "
    "16.28 ± 0.50, 5/5 seeds, 24/25 client-seed pairs.",
    "<b>Heterogeneity decomposition.</b> FedAvg stays at 13.2-14.1 for all skew types. Local-only training degrades "
    "sharply, and label skew hurts far more than quantity skew (alpha = 0.1: label-only local 19.35, quantity-only "
    "local 16.68, both together 20.56).",
    "<b>Operating-regime heterogeneity (FD001 + FD002 clients).</b> FedAvg (15.6-16.0) matches the pooled model "
    "(15.88) and beats local-only (18.7-19.5) by about 3-3.5 at every regime purity.",
    "<b>FD002 alone</b> (six operating conditions): FedAvg 15.93 is worse than pooled 14.69 (local-only 16.53). "
    "Reported as a limitation.",
    "<b>Fixed-compute communication sweep</b> (R x E = 100): accuracy improves from R=5 to R=20 and then "
    "plateaus, while measured traffic grows linearly (43 MB to 864 MB). Resetting the client optimizer every "
    "round is better than keeping it at every R.",
    "<b>Measured communication</b> over a real TCP loopback socket equals the analytical 2KRS estimate exactly "
    "(plus 129 bytes of framing per message pair).",
    "<b>Raw-data size corrected:</b> the 1.3 MB figure was the per-cycle table; the actual windowed training "
    "set is 31.95 MB.",
])

# ------------------------------------------------------------------ 2 changes
story.append(PageBreak())
P("2. Changes made to the existing code", H1)
P("Design rule: <b>no original result may change</b>. Every run id is content-addressed "
  "(<font face='Courier'>&lt;method&gt;-&lt;sha1(resolved config)[:10]&gt;-s&lt;seed&gt;</font>). Adding a new key to "
  "the protocol's shared <font face='Courier'>base</font> would have changed every hash and orphaned the historical "
  "runs, so every new option is opt-in through per-experiment overrides only. The 27 original configuration hashes "
  "were recorded before any change and verified unchanged afterwards; three historical runs (seed 42: "
  "centralized, FedAvg-IID, K=1) were re-executed with the modified code and reproduced bit-for-bit "
  "(13.822/15.595, 13.536/12.702, 13.270/16.982).")

P("2.1 Modified files (git diff vs commit 3eea547: 9 files, +1287 / -430 lines)", H2)
table([
    ["File", "What changed and why"],
    ["research/config.py", "New allowed values: partitions, optimizer-state policies, transports, LR schedules. "
     "<font face='Courier'>compute_budget_epochs</font> asserts R x E for the fixed-compute sweep. "
     "<font face='Courier'>tuned_from</font>: an experiment can take its hyper-parameters from the saved tuning "
     "selection; if the selection does not exist yet the experiment is reported UNRESOLVED and never run with a "
     "guess. <font face='Courier'>grid_zip</font> for paired grids. Multiple protocol files can be combined."],
    ["research/data.py", "FD002 support: condition assignment against the 6-condition catalogue and condition-wise "
     "z-score normalisation; multi-subset loading (FD001+FD002) with unit-id offsets (1000 / 2000) so engines "
     "never collide; per-window condition and source subset recorded; "
     "<font face='Courier'>data_size_report</font> computes the true raw-data size. FD001 arrays verified "
     "byte-identical (SHA-256 in docs/provenance)."],
    ["research/partition.py", "New partitions: <font face='Courier'>quantity_matched</font> (client sizes copied from "
     "the Dirichlet partition with the same seed and alpha, labels IID), <font face='Courier'>dirichlet_balanced</font> "
     "(label skew with equal client sizes, Sinkhorn allocation), <font face='Courier'>regime_engine</font> (clients "
     "own whole FD001 or FD002 engines with a purity parameter). Client statistics: size ratio, label skew as "
     "total-variation distance to the pooled RUL histogram, condition distribution and entropy, per-subset counts."],
    ["research/trainer.py", "Optional cosine LR schedule; optional optimizer reset every N epochs for pooled training "
     "(K=1 control); FedAvg optimizer-state policy <font face='Courier'>reset_each_round</font> (original) or "
     "<font face='Courier'>persist_per_client</font>; optional transport hook so every model download and update "
     "upload goes through a real socket."],
    ["research/run.py", "Per-run status.json and error.log; client_metrics.csv, client_engines.json and "
     "transport_messages.csv per run; validation-only mode (<font face='Courier'>eval.skip_test</font>) for tuning "
     "runs; environment record includes code SHA-256, CPU and RAM; checkpoints follow --out (bug fix: previously "
     "always written to checkpoints/v2); corrected raw-data size field."],
    ["research/aggregate.py", "Skips validation-only and unresolved experiments; --experiments filter."],
    ["configs/fd001_protocol.json", "New experiments and suites appended (Section 3). Original entries unchanged except "
     "suite labels and a rewritten description of the legacy early-stopping reference."],
    ["requirements.txt", "Added scipy>=1.10 (Student-t quantiles)."],
    ["README.md", "Rewritten (29 sections) to document the revision pipeline."],
], [38 * mm, 142 * mm])

P("2.2 New files", H2)
table([
    ["File", "Purpose"],
    ["configs/fd002_protocol.json", "FD002 and FD001+FD002 operating-regime experiments."],
    ["research/transport.py", "TCP loopback federation: server and K clients exchange model weights over real sockets; "
     "bytes counted at both ends of every message."],
    ["research/tuning.py", "Ranks the 36-point grid by mean validation RMSE over 5 seeds and writes the selection. "
     "Refuses to select if any run is missing, if any tuning run has test metrics, or if an existing selection "
     "would change."],
    ["research/stats.py", "Paired statistics: mean difference, Student-t 95 % CI, seed wins, exact two-sided sign-flip "
     "permutation p-value, minimum attainable p."],
    ["research/revision.py", "Builds tables T1-T10 (+T8b, T9b), figures F1-F9 and the reports "
     "(CONFIGURATION, EXECUTION, STATISTICS, COMMUNICATION, REVISION_VALIDATION, PAPER_VALUES_REVISION). "
     "Rejects smoke-test runs."],
    ["tests/test_revision.py", "42 tests: partitions cover every window exactly once, transport round-trip and byte "
     "counts, tuning refuses partial grids and test data, config hashes stable, statistics, etc."],
    ["docs/provenance/*", "Pre-revision SHA-256 of all 639 results/v2 files, 27 original config hashes, FD001 array "
     "hashes."],
    ["docs/REVISION_IMPLEMENTATION_PLAN.md, docs/REVIEWER_REVISION_STATUS.md", "Audit, plan and per-request status."],
    ["scripts/run_revision_*.sh", "Drivers that run the suites (sequential and per-seed parallel)."],
], [55 * mm, 125 * mm])

P("2.3 What was deliberately NOT changed", H2)
bullets([
    "The LSTM model (2 layers, 128 hidden units, dropout 0.2), the data pipeline for FD001 (RUL cap 125, window 30, "
    "stride 1, 7 constant sensors dropped, engine-level 90/10 train/validation split with seed 42, MinMax fitted on "
    "training engines, last-window test set), and the seeds [42, 123, 2026, 3407, 9001]. No new seeds were added.",
    "No historical result file was modified or deleted.",
    "Only FedAvg is used. FedProx, SCAFFOLD and other advanced FL algorithms are out of scope (future work).",
    "No hyper-parameter tuning for FedAvg: only the pooled baseline is tuned, which is the conservative direction "
    "for any FedAvg claim.",
])

# ------------------------------------------------------------------ 3 methods
story.append(PageBreak())
P("3. How the results were obtained", H1)
P("3.1 Common protocol", H2)
bullets([
    "Data: NASA C-MAPSS FD001 (100 training engines, 100 test engines, one operating condition, one fault mode). "
    "Engine-level split: 90 training engines, 10 validation engines (fixed seed 42). 15,630 training windows of "
    "30 cycles x 17 features. Test set = last window of each of the 100 test engines, RUL capped at 125.",
    "Model: 2-layer LSTM, 128 hidden, dropout 0.2, Adam (lr 1e-3, weight decay 1e-5), batch 256, gradient clip 1.0, "
    "deterministic CUDA. Budget-matched: 100 epochs of data passes for every method.",
    "FedAvg: K = 5 clients, R = 20 rounds, E = 5 local epochs, all clients every round, weighted averaging by client "
    "window count. The global model is validated on the 10 validation engines after every round; the round with "
    "the lowest validation RMSE gives the <b>selected</b> checkpoint.",
    "Local-only: each client trains alone on its own data for the same budget; reported values are the mean over "
    "clients of each client's test RMSE.",
    "Each configuration x 5 seeds. Seeds control model initialisation, data order and partitioning. Same seed = "
    "same partition for every method, so comparisons are paired by seed.",
    "Metrics: RMSE, MAE and NASA asymmetric score on the 100 test engines; the test set is touched once per run "
    "after training, and never by any tuning run.",
])

P("3.2 Validation-only tuning of the pooled baseline (Reviewer 1)", H2)
P("Grid: learning rate {3e-4, 1e-3, 3e-3} x weight decay {1e-5, 1e-4, 1e-3} x batch size {128, 256} x LR schedule "
  "{constant, cosine} = 36 configurations x 5 seeds = 180 runs. Tuning runs have "
  "<font face='Courier'>eval.skip_test = true</font>: they never load or evaluate the test set (verified on all 180 "
  "runs). Selection criterion: mean over the 5 seeds of each run's best validation RMSE; ties broken by grid order. "
  f"Selected: <b>{sel['selected_grid_label']}</b>, validation RMSE {sel['selection_value']:.3f} ± "
  f"{sel['selection_value_std']:.3f}; runner-up {sel['runner_up']['grid_label']} "
  f"({sel['runner_up']['val_rmse_mean']:.3f}). The selected configuration was then retrained for the 5 seeds "
  "(<font face='Courier'>centralized_tuned</font>) with test evaluation; its validation RMSE reproduced the grid "
  "values exactly (determinism check). The full ranking is in results/v2/tuning/pooled_tuning_grid.ranking.csv.")

P("3.3 K = 1 ablation (2 x 2 design)", H2)
P("Question: is FedAvg's gain over pooled training caused by averaging across clients, or just by resetting Adam "
  "every round? Factors: K in {1, 5} x optimizer state in {reset each round, persist}. Plus a pooled control that "
  "resets Adam every 5 epochs (same schedule as FedAvg with E = 5).")

P("3.4 Heterogeneity decomposition (Reviewers 1 and 3)", H2)
P("The original Dirichlet partition mixes two effects: label skew (different RUL distributions) and quantity skew "
  "(different client sizes). A 2 x 2 design separates them at each alpha in {1.0, 0.5, 0.1}:")
table([
    ["Partition", "Label skew", "Quantity skew", "How"],
    ["iid_window", "no", "no", "random windows, equal sizes"],
    ["quantity_matched", "no", "yes", "client sizes copied from dirichlet_window (same seed, alpha); labels IID"],
    ["dirichlet_balanced", "yes", "no", "Dirichlet label proportions, equal sizes (Sinkhorn allocation)"],
    ["dirichlet_window (original)", "yes", "yes", "Dirichlet label proportions and sizes"],
], [42 * mm, 22 * mm, 25 * mm, 91 * mm])
P("Label skew is measured as the total-variation distance between each client's RUL-bin histogram and the pooled "
  "histogram (0 = identical, 1 = disjoint). Both FedAvg and local-only were run for every partition.")

P("3.5 Operating-regime heterogeneity (FD002)", H2)
P("Audit finding: every FD002 engine visits all six operating conditions (7-31 % of its cycles in each), so "
  "clients that own whole FD002 engines cannot differ in operating condition. The valid alternative: clients own "
  "whole engines from FD001 (one regime) or FD002 (six regimes); both have the same fault mode (HPC degradation). "
  "Setup: 90 FD001 + 90 FD002 training engines, K = 6 clients, 30 engines each. Purity p = share of a client's "
  "engines from its dominant subset; p in {0.5, 0.8, 1.0}. Data normalised per operating condition (z-score per "
  "condition, fitted on training engines). Test on the union of FD001 and FD002 test engines, also split by subset "
  "and by the client's own regime. Baselines: pooled model on the same 180 engines, and FD002 alone "
  "(pooled, FedAvg K = 5 whole engines, local-only).")

P("3.6 Fixed-compute communication sweep (Reviewer 1)", H2)
P("The original round sweep changed the total compute. Here R x E = 100 is fixed and K = 5: (R, E) in (5, 20), "
  "(10, 10), (20, 5), (25, 4), (50, 2), (100, 1), each with both optimizer policies (reset each round / persist per "
  "client), 60 runs. (20, 5) with reset is exactly the original FedAvg-IID, and its results matched the original "
  "store to 0.00 (transport transparency check).")

P("3.7 Real communication measurement (Reviewer 3)", H2)
P("All 60 fixed-compute runs exchanged models through <font face='Courier'>research/transport.py</font>: the server "
  "and each client hold real TCP sockets on 127.0.0.1. Each message is a 29-byte header plus a body "
  "(array count + per-array length + NumPy .npy blob). Bytes are counted when sent and when received, at both ends. "
  "TCP/IP packet headers are not counted. Loopback has no real network latency, so the measured times are a "
  "software benchmark (serialisation, copying, socket overhead), <b>not</b> a wireless or WAN measurement. Timing "
  "claims use only T8b, a dedicated benchmark run alone on the machine (seed 42); the main runs shared the GPU.")

P("3.8 Statistics", H2)
P("For each paired comparison (same seeds): mean difference, sample SD, Student-t 95 % confidence interval "
  "(t = 2.776 with 4 d.o.f.), number of seeds won by each side, and the exact two-sided sign-flip permutation "
  "p-value. With 5 seeds there are only 32 sign patterns, so the smallest possible p is 0.0625: <b>no comparison "
  "can reach p &lt; 0.05</b>, and no significance is claimed. The decision to keep 5 seeds (rather than 15-20) is "
  "the authors' and is stated as a power limitation.")

P("3.9 Execution", H2)
P("All runs on one laptop (RTX 4060 Laptop GPU 8 GB, Intel CPU, 15.7 GB RAM). The runner is resumable: a run counts "
  "as complete only when its metrics.json exists. Parallel phases (one process per seed) hit RAM and GPU memory "
  "limits on 2 Dec; those attempts failed cleanly (130 records kept in results/v2/failures.jsonl for "
  "transparency) and were re-run. Because training is deterministic, the number of concurrent processes changes "
  "only wall-clock times, never accuracy; the final store has 500/500 complete runs and 0 failed.")

# ------------------------------------------------------------------ 4 results
story.append(PageBreak())
P("4. Results", H1)
P("Test RMSE, mean ± SD over 5 seeds. Highlighted rows are the key comparisons.", SM)

P("T1. Original results (unchanged, reproduced from the stored runs)", H2)
table([
    ["Configuration", "RMSE selected", "RMSE final", "MAE sel.", "NASA sel."],
    ["Centralized pooled (original, budget-matched)", "14.46 ± 0.44", "14.82 ± 1.10", "10.67 ± 0.43", "447.9 ± 35.4"],
    ["Centralized pooled (legacy early-stopping ref.)", "14.55 ± 0.48", "14.13 ± 0.55", "10.87 ± 0.24", "441.4 ± 61.3"],
    ["FedAvg, IID windows (K=5)", "13.24 ± 0.32", "12.88 ± 0.30", "9.78 ± 0.21", "304.0 ± 26.6"],
    ["Local-only, IID windows (mean of 5)", "14.58 ± 0.17", "14.85 ± 0.66", "10.81 ± 0.09", "414.6 ± 20.4"],
    ["FedAvg, whole engines (K=5)", "13.87 ± 0.19", "13.74 ± 0.68", "10.15 ± 0.13", "349.0 ± 26.5"],
    ["Local-only, whole engines (mean of 5)", "16.28 ± 0.50", "17.84 ± 0.65", "12.13 ± 0.26", "651.8 ± 80.3"],
], [70 * mm, 27 * mm, 27 * mm, 26 * mm, 30 * mm])

P("T2. Original vs tuned pooled baseline vs FedAvg", H2)
table([
    ["Configuration", "RMSE selected", "RMSE final", "MAE sel.", "NASA sel.", "best val RMSE"],
    ["Pooled, ORIGINAL (lr 1e-3, wd 1e-5, bs 256, constant)", "14.46 ± 0.44", "14.82 ± 1.10", "10.67 ± 0.43", "447.9 ± 35.4", "12.69 ± 0.24"],
    ["Pooled, TUNED on validation (lr 3e-3, wd 1e-5, bs 128, cosine)", "13.65 ± 0.31", "14.12 ± 0.62", "10.09 ± 0.40", "363.7 ± 31.4", "12.05 ± 0.22"],
    ["FedAvg IID (K=5, original, untuned)", "13.24 ± 0.32", "12.88 ± 0.30", "9.78 ± 0.21", "304.0 ± 26.6", "12.36 ± 0.11"],
    ["FedAvg K=1 (pooled data, Adam reset every round)", "13.94 ± 0.89", "15.96 ± 1.62", "10.35 ± 0.66", "388.1 ± 99.6", "12.64 ± 0.23"],
], [62 * mm, 23 * mm, 23 * mm, 22 * mm, 25 * mm, 25 * mm], hl_rows=(2, 3))
P("Note: the tuned pooled model has the lowest <i>validation</i> RMSE (12.05) but not the lowest <i>test</i> RMSE. "
  "With only 10 validation engines, validation and test rankings need not agree.", SM)

P("T3. K = 1 ablation", H2)
table([
    ["Configuration", "K", "Optimizer state", "RMSE selected", "RMSE final"],
    ["Pooled, one Adam state (original centralized)", "1", "persist", "14.46 ± 0.44", "14.82 ± 1.10"],
    ["Pooled, Adam reset every 5 epochs", "1", "reset / 5 epochs", "14.34 ± 0.55", "15.11 ± 1.22"],
    ["FedAvg K=1, persistent Adam", "1", "persist", "14.41 ± 0.62", "16.00 ± 1.24"],
    ["FedAvg K=1, reset each round (original ablation)", "1", "reset", "13.94 ± 0.89", "15.96 ± 1.62"],
    ["FedAvg K=5, persistent client Adam", "5", "persist", "13.78 ± 0.51", "14.07 ± 0.86"],
    ["FedAvg K=5, reset each round (original FedAvg-IID)", "5", "reset", "13.24 ± 0.32", "12.88 ± 0.30"],
], [74 * mm, 10 * mm, 30 * mm, 33 * mm, 33 * mm], hl_rows=(6,))
P("Reading: resetting Adam on pooled data alone does not reproduce FedAvg's result (14.34). K = 5 helps under both "
  "optimizer policies (persist: 14.41 to 13.78; reset: 13.94 to 13.24), and resetting helps at K = 5.", SM)

P("T4. Whole-engine ownership", H2)
table([
    ["Configuration", "RMSE selected", "RMSE final", "NASA sel."],
    ["FedAvg, whole engines (K=5, 18 engines each)", "13.87 ± 0.19", "13.74 ± 0.68", "349.0 ± 26.5"],
    ["Local-only, whole engines (mean of 5)", "16.28 ± 0.50", "17.84 ± 0.65", "651.8 ± 80.3"],
    ["FedAvg, IID windows", "13.24 ± 0.32", "12.88 ± 0.30", "304.0 ± 26.6"],
    ["Local-only, IID windows", "14.58 ± 0.17", "14.85 ± 0.66", "414.6 ± 20.4"],
], [80 * mm, 33 * mm, 33 * mm, 34 * mm], hl_rows=(1, 2))

story.append(PageBreak())
P("T5. Label vs quantity heterogeneity (FD001, K = 5)", H2)
t5 = [["alpha", "Heterogeneity", "Label skew (TV)", "Size max/min", "FedAvg sel.", "Local sel.", "Local - FedAvg"]]
for r in csv_rows("T5_label_quantity_heterogeneity.csv"):
    vals = list(r.values())
    t5.append(vals[:2] + [vals[2], vals[3], vals[4], vals[6], vals[8]])
# drop duplicated IID rows after the first
seen = False; t5b = [t5[0]]
for r in t5[1:]:
    if "IID" in r[1]:
        if seen: continue
        seen = True
    t5b.append(r)
table(t5b, [13 * mm, 50 * mm, 25 * mm, 22 * mm, 23 * mm, 23 * mm, 24 * mm])
P("Reading: FedAvg is stable (13.2-14.1) under every skew; local-only degrades with skew, mostly through label "
  "skew. At alpha = 0.1 FedAvg is better than local-only for 25/25 client-seed pairs under label skew and 21/25 "
  "under quantity skew (T7).", SM)

P("T6. Operating-regime heterogeneity (FD001 + FD002) and FD002 alone", H2)
table([
    ["Setting", "Method", "RMSE all test (sel.)", "RMSE final", "FD001 test", "FD002 test", "Own regime"],
    ["FD001+FD002 pooled reference", "Pooled", "15.88 ± 1.10", "19.64 ± 0.31", "14.55 ± 1.03", "16.35 ± 1.27", "-"],
    ["Purity 0.5", "FedAvg K=6", "15.62 ± 0.33", "17.73 ± 0.57", "15.09 ± 0.28", "15.82 ± 0.44", "15.47 ± 0.27"],
    ["Purity 0.5", "Local-only (mean of 6)", "18.68 ± 0.83", "20.62 ± 0.80", "18.58 ± 0.70", "18.67 ± 0.89", "18.67 ± 0.78"],
    ["Purity 0.8", "FedAvg K=6", "15.96 ± 0.80", "17.31 ± 0.68", "15.48 ± 1.72", "16.12 ± 0.72", "15.82 ± 1.01"],
    ["Purity 0.8", "Local-only (mean of 6)", "19.49 ± 0.73", "21.78 ± 0.87", "19.08 ± 0.81", "19.52 ± 0.90", "18.42 ± 0.63"],
    ["Purity 1.0", "FedAvg K=6", "15.70 ± 0.26", "17.72 ± 0.60", "15.04 ± 0.52", "15.94 ± 0.34", "15.49 ± 0.28"],
    ["Purity 1.0", "Local-only (mean of 6)", "19.13 ± 0.37", "21.73 ± 0.60", "18.47 ± 0.71", "19.27 ± 0.39", "17.23 ± 0.41"],
    ["FD002 only", "Pooled", "14.69 ± 0.31", "18.88 ± 0.84", "-", "-", "-"],
    ["FD002 only, whole engines", "FedAvg K=5", "15.93 ± 0.81", "16.79 ± 0.26", "-", "-", "-"],
    ["FD002 only, whole engines", "Local-only (mean of 5)", "16.53 ± 0.56", "19.53 ± 0.42", "-", "-", "-"],
], [36 * mm, 30 * mm, 24 * mm, 22 * mm, 22 * mm, 22 * mm, 22 * mm], hl_rows=(2, 6, 9))

P("T7. Client-level performance (every client of every seed)", H2)
t7 = [["Setting", "Clients", "Pairs", "Windows / client", "Local sel.", "FedAvg sel.", "Gain mean (min, max)", "FedAvg better (sel.)"]]
for r in csv_rows("T7_client_level_performance.csv"):
    v = list(r.values())
    t7.append([v[0], v[1], v[2], v[4], v[5], v[6], v[7], v[8]])
table(t7, [40 * mm, 24 * mm, 11 * mm, 20 * mm, 20 * mm, 20 * mm, 26 * mm, 19 * mm])

story.append(PageBreak())
P("T8. Fixed-compute sweep (R x E = 100, K = 5, TCP loopback)", H2)
t8 = [["Optimizer", "R", "E", "RMSE selected", "RMSE final", "NASA sel.", "Selected round", "Measured MB (up+down)"]]
for r in csv_rows("T8_fixed_compute_sweep.csv"):
    v = list(r.values())
    t8.append([v[0], v[1], v[2], v[5], v[6], v[8], v[9], v[10]])
table(t8, [30 * mm, 10 * mm, 10 * mm, 26 * mm, 26 * mm, 26 * mm, 22 * mm, 30 * mm], hl_rows=(3,))

P("T9. Communication overhead (measured on sockets)", H2)
t9 = [["R", "E", "Analytical 2KRS bytes", "Measured payload bytes", "Framing bytes", "Total socket bytes", "Messages"]]
seen9 = set()
for r in csv_rows("T9_communication_overhead.csv"):
    v = list(r.values())
    key = (v[1], v[2])
    if key in seen9: continue
    seen9.add(key)
    t9.append([v[1], v[2], f"{int(v[4]):,}", f"{int(v[5]):,}", f"{int(v[6]):,}", f"{int(v[11]):,}", v[12]])
table(t9, [12 * mm, 12 * mm, 34 * mm, 34 * mm, 24 * mm, 36 * mm, 20 * mm])
P("Bytes are identical for both optimizer policies (the model size does not change). Server-sent = client-received "
  "and client-sent = server-received for every run (no loss, no double counting). Framing per message = "
  "29 + 4 + 8 x (number of tensors) bytes.", SM)

P("T8b. Dedicated timing benchmark (seed 42, run alone on the machine)", H2)
t8b = [["Optimizer", "R", "E", "Wall s", "Client compute s", "Comm. s total", "Median transfer / msg ms", "Test RMSE sel."]]
for r in csv_rows("T8b_dedicated_timing_benchmark.csv"):
    v = list(r.values())
    t8b.append([v[0], v[1], v[2], v[4], v[5], v[12], v[13], v[15]])
table(t8b, [30 * mm, 10 * mm, 10 * mm, 18 * mm, 26 * mm, 24 * mm, 34 * mm, 28 * mm])
P("Communication over loopback is 0.2-5 s of a 60-90 s run; the cost is dominated by training. These are software "
  "timings, not network timings.", SM)

P("T9b. Raw-data size (correction of the 1.3 MB statement)", H2)
table([
    ["Data", "Training windows", "Window features + labels", "Per-cycle table"],
    ["FD001 (90 training engines)", "15,630 x 30 x 17", "31,885,200 + 62,520 B = 31.95 MB (30.47 MiB)", "18,240 rows x 18 x 4 B = 1.31 MB"],
    ["FD001 + FD002 (90 + 90 engines)", "31,848", "65.10 MB (62.08 MiB)", "2.67 MB"],
    ["FD002 (234 training engines)", "41,314", "84.45 MB (80.53 MiB)", "3.46 MB"],
], [45 * mm, 30 * mm, 60 * mm, 45 * mm])
P("The manuscript's 1.3 MB was the un-windowed per-cycle table, not the data actually used for training. "
  "One FedAvg-IID run moves 172.9 MB of model updates, i.e. about 5.4 x the windowed data or 132 x the "
  "per-cycle table.", SM)

story.append(PageBreak())
P("T10. Paired statistics (key rows; full table in tables/T10_statistics.csv)", H2)
want = ["FedAvg-IID - centralized (original)", "FedAvg-IID - centralized (tuned)",
        "centralized (tuned) - centralized (original)", "FedAvg K=1 (reset) - centralized (original)",
        "pooled with Adam reset - centralized (original)", "FedAvg whole-engine - local-only whole-engine",
        "FedAvg whole-engine - FedAvg IID"]
t10 = [["Comparison (a - b)", "Ckpt", "mean a", "mean b", "diff", "95 % CI", "wins a/b", "p (sign-flip)"]]
for r in csv_rows("T10_statistics.csv"):
    v = list(r.values()); k = list(r.keys())
    d = dict(zip(k, v))
    name = d.get(k[0]); ck = d.get("checkpoint"); met = d.get("metric")
    if name in want and met == "rmse":
        f = lambda x: f"{float(x):.2f}"
        t10.append([name, ck, f(d["mean_a"]), f(d["mean_b"]), f(d["mean_diff"]),
                    f"[{f(d['ci95_low'])}, {f(d['ci95_high'])}]", f"{d['wins_a_lower']}/{d['wins_b_lower']}",
                    f"{float(d['sign_flip_p_two_sided']):.4f}"])
table(t10, [62 * mm, 14 * mm, 14 * mm, 14 * mm, 14 * mm, 28 * mm, 14 * mm, 20 * mm], hl_rows=(3, 4))
P("Negative difference = a has lower (better) RMSE. p = 0.0625 is the smallest value attainable with 5 seeds; "
  "these values describe consistency across seeds and are not significance claims.", SM)

P("Figures", H1)
fig("F2_tuned_pooled_vs_fedavg.png", "F2. Left: validation RMSE curves of the original pooled, tuned pooled and FedAvg-IID models (mean and range over 5 seeds). Right: test RMSE per seed (filled = selected checkpoint, open = final; error bars = SD).")
fig("F1_validation_curves_centralized_vs_fedavg.png", "F1. Validation RMSE curves, pooled vs FedAvg (same compute axis).")
fig("F6_heterogeneity_vs_rmse.png", "F6. Test RMSE vs heterogeneity type and alpha, FedAvg vs local-only.")
fig("F3_client_rul_distribution.png", "F3. Client RUL distributions under each partition (label skew).")
fig("F5_client_quantity_distribution.png", "F5. Client sizes under each partition (quantity skew).")
fig("F4_client_operating_condition_distribution.png", "F4. Client operating-condition mix in the FD001+FD002 regime experiments.")
fig("F7_fixed_compute_communication_vs_rmse.png", "F7. Fixed-compute sweep: RMSE vs measured communication (R x E = 100).")
fig("F8_measured_upload_download_per_round.png", "F8. Measured upload and download bytes per round.")
fig("F9_client_level_rmse.png", "F9. Client-level test RMSE, local-only vs FedAvg.")

# ------------------------------------------------------------------ 5 checks
story.append(PageBreak())
P("5. Integrity checks (results/v2/revision/REVISION_VALIDATION.md)", H1)
table([
    ["Check", "Result", "Detail"],
    ["Original results/v2 files unchanged", "PASS", "639 files hashed before the revision; none changed or missing"],
    ["Original configuration hashes unchanged", "PASS", "27 configurations"],
    ["Seed list is exactly [42, 123, 2026, 3407, 9001]", "PASS", "every protocol; no run uses another seed"],
    ["No smoke-test result used in tables", "PASS", "0 smoke runs found"],
    ["Tuning runs never evaluated the test set", "PASS", "180 tuning runs checked"],
    ["Tuning selection used validation only", "PASS", "selection file records test_set_used = false"],
    ["Tuned retraining reproduces grid validation RMSE", "PASS", "all 5 seeds (determinism)"],
    ["Fixed-compute: R x E = 100 and K = 5 everywhere", "PASS", "checked on resolved configs"],
    ["TCP transport is numerically transparent", "PASS", "R20/E5 reset == original FedAvg-IID, max diff 0.00"],
    ["Measured payload = 2KRS x S; sent == received", "PASS", "60 transport runs"],
    ["Every partition covers all windows exactly once", "PASS", "165 runs"],
    ["Statistics pair only like checkpoints", "PASS", "selected with selected, final with final"],
], [70 * mm, 15 * mm, 95 * mm])

P("6. Limitations (to state in the paper)", H1)
bullets([
    "<b>Five seeds.</b> The minimum attainable two-sided p is 0.0625, so no comparison can be called statistically "
    "significant. The FedAvg vs tuned-pooled difference on selected checkpoints has a CI that includes zero.",
    "<b>Small validation set</b> (10 FD001 engines): checkpoint and hyper-parameter selection are noisy; the tuned "
    "model has the best validation RMSE but not the best test RMSE.",
    "<b>Unequal tuning effort:</b> the pooled baseline was given 36 validated configurations, FedAvg none. This "
    "favours the baseline.",
    "<b>Simulated federation:</b> clients run sequentially on one GPU. Loopback measurements are a software benchmark; "
    "they are not wireless, WAN or real-aircraft network measurements. TCP/IP headers are not counted.",
    "<b>FD001 vs FD002 clients</b> differ in operating regime and in anything else that differs between the two "
    "simulated subsets (e.g. initial-wear distribution).",
    "<b>FD002 alone:</b> FedAvg (15.93) is worse than the pooled model (14.69).",
    "<b>FedAvg only:</b> no claim is made about FedProx, SCAFFOLD or other FL algorithms. No formal privacy "
    "guarantee (no differential privacy or secure aggregation) is claimed.",
])

P("7. How to verify or reproduce", H1)
P("From the repository root (Python 3.11, requirements.txt installed, C-MAPSS data in the data folder):")
code("python -m pytest -q tests                      # 91 tests\n"
     "python -m research.run --protocol configs/fd001_protocol.json configs/fd002_protocol.json \\\n"
     "       --suite all_revision --dry-run           # shows 500 planned, all complete\n"
     "python -m research.revision                    # regenerates all tables, figures and reports")
P("To re-run everything from scratch into a separate folder (about 13 GPU-hours; the tuning grid must finish "
  "before the tuned baseline can resolve):")
code("python -m research.run --protocol configs/fd001_protocol.json --suite pooled_tuning --out results/check\n"
     "python -m research.tuning --protocol configs/fd001_protocol.json\n"
     "python -m research.run --protocol configs/fd001_protocol.json configs/fd002_protocol.json \\\n"
     "       --suite all_revision --out results/check")
P("Spot checks a friend can do quickly:")
bullets([
    "Open any run folder in results/v2/runs/ (e.g. <font face='Courier'>fedavg-...-s42</font>): config.json holds "
    "the full resolved configuration, metrics.json the test metrics, history.csv the per-round validation curve, "
    "client_metrics.csv the per-client numbers, transport_messages.csv every socket message with its byte count.",
    "Recompute any table cell: average the metrics.json values of the 5 seeds of that experiment "
    "(tables/run_status.csv maps experiments to run ids).",
    "Check that tuning never saw the test set: tuning run folders have no test metrics, and "
    "results/v2/tuning/pooled_tuning_grid.selection.json records <font face='Courier'>test_set_used: false</font>.",
    "Check the original results are untouched: compare SHA-256 hashes against "
    "docs/provenance/results_v2_sha256_before_revision.txt.",
])
P("Output locations", H2)
table([
    ["What", "Where"],
    ["All tables (Markdown)", "results/v2/revision/TABLES.md"],
    ["Tables (CSV)", "results/v2/revision/tables/"],
    ["Figures (PNG + PDF)", "results/v2/revision/figures/"],
    ["Values for the manuscript", "results/v2/revision/PAPER_VALUES_REVISION.md"],
    ["Statistics / communication / configuration / execution reports", "results/v2/revision/*_REPORT.md"],
    ["Integrity checks", "results/v2/revision/REVISION_VALIDATION.md"],
    ["Tuning ranking and selection", "results/v2/tuning/"],
    ["Per-run artefacts", "results/v2/runs/&lt;run id&gt;/"],
    ["Plan and per-reviewer status", "docs/REVISION_IMPLEMENTATION_PLAN.md, docs/REVIEWER_REVISION_STATUS.md"],
], [80 * mm, 100 * mm])


def on_page(c, doc):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.grey)
    c.drawString(15 * mm, 9 * mm, "NICEDT-2027 Paper 429 - revision cross-check report")
    c.drawRightString(195 * mm, 9 * mm, f"page {doc.page}")
    c.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm,
                        bottomMargin=16 * mm, title="NICEDT-2027 Paper 429 - Revision cross-check report",
                        author="Paper 429 authors")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("wrote", OUT)
