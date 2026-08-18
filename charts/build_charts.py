#!/usr/bin/env python3
"""Build worldwide car-sales charts from IEA / OWID / OICA figures."""

from __future__ import annotations

import csv
import json
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent

# Passenger cars (IEA definition), millions. Electric split from Our World in Data
# (IEA Global EV Outlook 2026). Full hybrids (FHEV, not plug-in) are IEA-aligned
# estimates: 2024 FHEV+MHEV = 12.5M of which MHEV = 45%; 2025 FHEV scaled from
# Toyota's 4.43M HEV deliveries. Mild hybrids stay inside ICE, matching IEA.
YEARS = list(range(2010, 2026))

EV = [0.007, 0.049, 0.119, 0.201, 0.330, 0.520, 0.780, 1.20, 2.05, 2.08, 2.98, 6.60, 10.20, 13.70, 17.50, 21.20]
NONEV = [
    62.076, 68.007, 69.881, 69.109, 74.670, 75.951, 81.325, 84.514, 83.367,
    74.957, 64.747, 64.368, 57.800, 62.411, 65.833, 63.600,
]
BEV_SHARE_PCT = [
    0.0113, 0.0588, 0.0843, 0.1587, 0.2667, 0.4315, 0.5724, 0.8867, 1.6390,
    1.9471, 2.9530, 6.6227, 10.7353, 12.4818, 13.2000, 16.5094,
]
PHEV_SHARE_PCT = [
    0.0007, 0.0132, 0.0857, 0.1313, 0.1733, 0.2485, 0.3776, 0.5133, 0.7610,
    0.7529, 1.4470, 2.6773, 4.2647, 5.5182, 7.8000, 8.4906,
]
# Full hybrids only (not mild, not plug-in)
FHEV = [1.40, 1.55, 1.70, 1.90, 2.15, 2.40, 2.70, 3.50, 3.80, 4.00, 3.60, 4.50, 5.40, 6.20, 6.90, 7.50]

# 2026 IEA update (H1 run-rate): EV 23M, 29% of a slightly smaller car market
YEAR_2026 = 2026
EV_2026, TOTAL_2026, FHEV_2026 = 23.0, 23.0 / 0.29, 8.0
BEV_2026, PHEV_2026 = 15.4, 7.6  # keep ~67% BEV of EVs

REGIONS_2025 = [
    # name, total, EV (OWID 2025)
    ("Китай", 25.09, 13.30),
    ("Европа", 15.36, 4.30),
    ("США", 15.30, 1.53),
    ("Индия", 4.25, 0.17),
    ("Япония", 3.40, 0.10),
    ("Прочие", 21.40, 1.80),
]

# OICA 2025: all motor vehicles (cars + trucks + buses)
OICA_2025 = [
    ("Азия / Океания / Ближний Восток", 55.02),
    ("Америка", 24.86),
    ("Европа", 18.63),
    ("Африка", 1.29),
]


def series() -> dict:
    total = [e + n for e, n in zip(EV, NONEV)]
    bev = [t * s / 100 for t, s in zip(total, BEV_SHARE_PCT)]
    phev = [t * s / 100 for t, s in zip(total, PHEV_SHARE_PCT)]
    ice = [t - b - p - h for t, b, p, h in zip(total, bev, phev, FHEV)]
    return {
        "years": YEARS,
        "total": total,
        "bev": bev,
        "phev": phev,
        "hev": FHEV,
        "ice": ice,
        "ev": EV,
    }


def fmt_m(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def write_csv(data: dict) -> None:
    path = ROOT / "global_car_sales.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "year",
                "total_million",
                "ice_incl_mild_hybrid_million",
                "full_hybrid_hev_million",
                "plugin_hybrid_phev_million",
                "battery_electric_bev_million",
                "notes",
            ]
        )
        for i, y in enumerate(data["years"]):
            note = "OWID/IEA" if True else ""
            hev_note = "FHEV estimate (IEA 2024 anchor; Toyota 2025)"
            w.writerow(
                [
                    y,
                    round(data["total"][i], 3),
                    round(data["ice"][i], 3),
                    round(data["hev"][i], 3),
                    round(data["phev"][i], 3),
                    round(data["bev"][i], 3),
                    hev_note,
                ]
            )
        ice26 = TOTAL_2026 - BEV_2026 - PHEV_2026 - FHEV_2026
        w.writerow(
            [
                2026,
                round(TOTAL_2026, 3),
                round(ice26, 3),
                FHEV_2026,
                PHEV_2026,
                BEV_2026,
                "IEA 2026e (H1 trends); EV 23M / 29% share",
            ]
        )


def style_axes(ax, facecolor="#0b1220") -> None:
    ax.set_facecolor(facecolor)
    ax.tick_params(colors="#cbd5e1", labelsize=10)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.yaxis.grid(True, color="#1e293b", linewidth=0.8)
    ax.set_axisbelow(True)


def render_png(data: dict) -> Path:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titleweight": "bold",
            "figure.facecolor": "#070b14",
            "savefig.facecolor": "#070b14",
            "text.color": "#e2e8f0",
        }
    )

    colors = {
        "ice": "#64748b",
        "hev": "#22c55e",
        "phev": "#14b8a6",
        "bev": "#38bdf8",
    }

    fig = plt.figure(figsize=(16.5, 21.2), dpi=140)
    fig.suptitle(
        "Мировые продажи новых автомобилей\nэлектро · гибриды · обычные ДВС",
        fontsize=24,
        fontweight="bold",
        color="#f8fafc",
        y=0.988,
        linespacing=1.25,
    )
    fig.text(
        0.5,
        0.955,
        "Легковые автомобили, млн шт.  ·  2010–2025  ·  источники: МЭА / Our World in Data, OICA",
        ha="center",
        fontsize=11.5,
        color="#94a3b8",
    )

    gs = fig.add_gridspec(
        5,
        2,
        height_ratios=[0.28, 1.15, 0.95, 0.95, 0.28],
        hspace=0.42,
        wspace=0.22,
        left=0.07,
        right=0.97,
        top=0.93,
        bottom=0.035,
    )

    kpi_ax = fig.add_subplot(gs[0, :])
    kpi_ax.axis("off")
    kpis = [
        ("Всего легковых, 2025", f"{fmt_m(data['total'][-1])} млн", "#e2e8f0"),
        ("Электромобили (BEV)", f"{fmt_m(data['bev'][-1])} млн · 17%", "#38bdf8"),
        ("Гибриды HEV + PHEV", f"{fmt_m(data['hev'][-1] + data['phev'][-1])} млн · 17%", "#22c55e"),
        ("Обычные ДВС + MHEV", f"{fmt_m(data['ice'][-1])} млн · 66%", "#94a3b8"),
    ]
    for i, (label, value, color) in enumerate(kpis):
        x0 = 0.01 + i * 0.247
        kpi_ax.add_patch(
            FancyBboxPatch(
                (x0, 0.08),
                0.232,
                0.84,
                boxstyle="round,pad=0.015,rounding_size=0.03",
                transform=kpi_ax.transAxes,
                facecolor="#111827",
                edgecolor="#334155",
            )
        )
        kpi_ax.text(x0 + 0.02, 0.68, label, transform=kpi_ax.transAxes, color="#94a3b8", fontsize=9.5)
        kpi_ax.text(x0 + 0.02, 0.28, value, transform=kpi_ax.transAxes, color=color, fontsize=16, fontweight="bold")

    ax1 = fig.add_subplot(gs[1, :])
    years = data["years"]
    ice, hev, phev, bev = data["ice"], data["hev"], data["phev"], data["bev"]
    ax1.stackplot(
        years,
        ice,
        hev,
        phev,
        bev,
        colors=[colors["ice"], colors["hev"], colors["phev"], colors["bev"]],
        labels=[
            "ДВС, включая мягкие гибриды (MHEV)",
            "Полные гибриды (HEV, без розетки)",
            "Подзаряжаемые гибриды (PHEV)",
            "Электромобили (BEV)",
        ],
        alpha=0.95,
    )
    ax1.plot(years, data["total"], color="#f8fafc", linewidth=2.2, label="Всего легковых")
    ax1.set_xlim(2010, 2025)
    ax1.set_ylabel("млн автомобилей", color="#cbd5e1")
    ax1.set_title("Продажи по типу силовой установки", loc="left", fontsize=14, pad=10, color="#f1f5f9")
    ax1.legend(loc="upper left", frameon=False, fontsize=9.5, labelcolor="#e2e8f0", ncol=2)
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
    style_axes(ax1)
    ax1.annotate(
        f"2025: {fmt_m(data['total'][-1])} млн",
        xy=(2025, data["total"][-1]),
        xytext=(2019.2, 88),
        color="#f8fafc",
        fontsize=10,
        arrowprops=dict(arrowstyle="->", color="#94a3b8"),
    )

    # 2025 mix
    ax2 = fig.add_subplot(gs[2, 0])
    sizes = [ice[-1], hev[-1], phev[-1], bev[-1]]
    labels = [
        f"ДВС + MHEV  {fmt_m(ice[-1])} млн ({ice[-1]/data['total'][-1]*100:.0f}%)",
        f"Полные HEV  {fmt_m(hev[-1])} млн ({hev[-1]/data['total'][-1]*100:.0f}%)",
        f"PHEV  {fmt_m(phev[-1])} млн ({phev[-1]/data['total'][-1]*100:.0f}%)",
        f"BEV  {fmt_m(bev[-1])} млн ({bev[-1]/data['total'][-1]*100:.0f}%)",
    ]
    wedges, _ = ax2.pie(
        sizes,
        colors=[colors["ice"], colors["hev"], colors["phev"], colors["bev"]],
        startangle=90,
        wedgeprops=dict(width=0.52, edgecolor="#070b14", linewidth=2),
    )
    ax2.text(0, 0.10, "2025", ha="center", va="center", fontsize=13, color="#94a3b8")
    ax2.text(0, -0.10, f"{fmt_m(data['total'][-1])} млн", ha="center", va="center", fontsize=18, fontweight="bold", color="#f8fafc")
    ax2.set_title("Структура рынка, 2025", loc="left", fontsize=14, color="#f1f5f9", pad=8)
    ax2.legend(
        wedges,
        labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.08),
        frameon=False,
        fontsize=9,
        labelcolor="#e2e8f0",
    )

    # Share over time
    ax3 = fig.add_subplot(gs[2, 1])
    tot = data["total"]
    ice_s = [a / t * 100 for a, t in zip(ice, tot)]
    hev_s = [a / t * 100 for a, t in zip(hev, tot)]
    phev_s = [a / t * 100 for a, t in zip(phev, tot)]
    bev_s = [a / t * 100 for a, t in zip(bev, tot)]
    ax3.stackplot(
        years,
        ice_s,
        hev_s,
        phev_s,
        bev_s,
        colors=[colors["ice"], colors["hev"], colors["phev"], colors["bev"]],
        alpha=0.95,
    )
    ax3.set_xlim(2010, 2025)
    ax3.set_ylim(0, 100)
    ax3.set_ylabel("% новых продаж", color="#cbd5e1")
    ax3.set_title("Доля рынка, %", loc="left", fontsize=14, color="#f1f5f9", pad=10)
    ax3.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    style_axes(ax3)
    ax3.annotate("BEV 16,5%", xy=(2025, ice_s[-1] + hev_s[-1] + phev_s[-1] + bev_s[-1] * 0.45),
                 xytext=(2018.6, 88), fontsize=9, color="#38bdf8",
                 arrowprops=dict(arrowstyle="->", color="#38bdf8"))
    ax3.annotate("EV 25%", xy=(2025, ice_s[-1] + hev_s[-1] + phev_s[-1] * 0.3),
                 xytext=(2014.8, 58), fontsize=9, color="#5eead4",
                 arrowprops=dict(arrowstyle="->", color="#14b8a6"))

    # Regions
    ax4 = fig.add_subplot(gs[3, 0])
    names = [r[0] for r in REGIONS_2025]
    evs = [r[2] for r in REGIONS_2025]
    ices = [r[1] - r[2] for r in REGIONS_2025]
    y = range(len(names))[::-1]
    ax4.barh(list(y), ices, color=colors["ice"], label="Не электро (ДВС + гибриды)")
    ax4.barh(list(y), evs, left=ices, color=colors["bev"], label="Электро (BEV + PHEV)")
    ax4.set_yticks(list(y))
    ax4.set_yticklabels(names)
    ax4.set_xlabel("млн шт., 2025", color="#cbd5e1")
    ax4.set_title("Крупнейшие рынки легковых авто, 2025", loc="left", fontsize=14, color="#f1f5f9")
    ax4.legend(frameon=False, fontsize=9, labelcolor="#e2e8f0")
    style_axes(ax4)
    for yi, (ice_v, ev_v, tot_v) in zip(y, zip(ices, evs, [r[1] for r in REGIONS_2025])):
        share = ev_v / tot_v * 100
        ax4.text(tot_v + 0.35, yi, f"{share:.0f}% EV", va="center", fontsize=8.5, color="#7dd3fc")

    # OICA all vehicles
    ax5 = fig.add_subplot(gs[3, 1])
    onames = [r[0] for r in OICA_2025]
    ovals = [r[1] for r in OICA_2025]
    bars = ax5.bar(onames, ovals, color=["#38bdf8", "#818cf8", "#22d3ee", "#34d399"])
    ax5.set_title("Все ТС (OICA), 2025: 99,8 млн", loc="left", fontsize=14, color="#f1f5f9")
    ax5.set_ylabel("млн шт.", color="#cbd5e1")
    ax5.tick_params(axis="x", labelsize=8)
    for tick in ax5.get_xticklabels():
        tick.set_ha("right")
        tick.set_rotation(18)
    for bar, val in zip(bars, ovals):
        ax5.text(bar.get_x() + bar.get_width() / 2, val + 0.8, fmt_m(val), ha="center", fontsize=10, color="#e2e8f0")
    style_axes(ax5)
    ax5.set_ylim(0, 64)

    ax_note = fig.add_subplot(gs[4, :])
    ax_note.axis("off")
    note = (
        "Легковые авто: Our World in Data по данным МЭА Global EV Outlook 2026 (BEV и PHEV — регистрации новых машин). "
        "Полные гибриды (HEV) — оценка по МЭА (в 2024 гибриды FHEV+MHEV = 12,5 млн, доля MHEV 45%) и продажам Toyota HEV 4,43 млн в 2025. "
        "Мягкие гибриды (48 В) учтены в ДВС, как в классификации МЭА. "
        "OICA — все новые автомобили, включая грузовики и автобусы (99,8 млн в 2025). "
        "Цифры округлены; разные агентства считают «автомобиль» чуть иначе."
    )
    wrapped = "\n".join(textwrap.wrap(note, width=145))
    ax_note.add_patch(
        FancyBboxPatch((0.0, 0.05), 1.0, 0.9, boxstyle="round,pad=0.02,rounding_size=0.02",
                       transform=ax_note.transAxes, facecolor="#111827", edgecolor="#334155")
    )
    ax_note.text(0.02, 0.5, wrapped, transform=ax_note.transAxes, va="center", ha="left", fontsize=9.2, color="#94a3b8")

    out = ROOT / "global-car-sales.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def render_html(data: dict) -> Path:
    payload = {
        "years": data["years"],
        "ice": [round(x, 2) for x in data["ice"]],
        "hev": [round(x, 2) for x in data["hev"]],
        "phev": [round(x, 2) for x in data["phev"]],
        "bev": [round(x, 2) for x in data["bev"]],
        "total": [round(x, 2) for x in data["total"]],
        "regions": [{"name": n, "total": t, "ev": e} for n, t, e in REGIONS_2025],
        "oica": [{"name": n, "value": v} for n, v in OICA_2025],
        "y2025": {
            "total": round(data["total"][-1], 2),
            "ice": round(data["ice"][-1], 2),
            "hev": round(data["hev"][-1], 2),
            "phev": round(data["phev"][-1], 2),
            "bev": round(data["bev"][-1], 2),
        },
        "y2026e": {
            "total": round(TOTAL_2026, 2),
            "ev": EV_2026,
            "share": 29,
        },
    }
    html = HTML_TEMPLATE.replace("__DATA__", json.dumps(payload, ensure_ascii=False))
    path = ROOT / "index.html"
    path.write_text(html, encoding="utf-8")
    return path


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Мировые продажи автомобилей — электро, гибриды, ДВС</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg: #070b14;
      --card: #0f172a;
      --line: #1e293b;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --ice: #64748b;
      --hev: #22c55e;
      --phev: #14b8a6;
      --bev: #38bdf8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(1200px 600px at 10% -10%, #12203a 0%, var(--bg) 55%);
      color: var(--text);
    }
    header { padding: 36px 24px 8px; max-width: 1200px; margin: 0 auto; }
    h1 { margin: 0 0 8px; font-size: clamp(1.6rem, 3vw, 2.4rem); letter-spacing: -0.03em; }
    .sub { color: var(--muted); max-width: 720px; line-height: 1.5; }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      max-width: 1200px;
      margin: 24px auto;
      padding: 0 24px;
    }
    .kpi {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 16px 18px;
    }
    .kpi b { display: block; font-size: 1.55rem; margin-top: 4px; }
    .kpi span { color: var(--muted); font-size: 0.85rem; }
    .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
    main {
      max-width: 1200px;
      margin: 0 auto 48px;
      padding: 0 24px;
      display: grid;
      gap: 16px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 18px;
      padding: 18px 18px 8px;
    }
    .card h2 { margin: 0 0 4px; font-size: 1.05rem; }
    .grid-2 { display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 16px; }
    @media (max-width: 900px) { .grid-2 { grid-template-columns: 1fr; } }
    canvas { width: 100% !important; }
    footer {
      max-width: 1200px;
      margin: 0 auto 40px;
      padding: 0 24px;
      color: var(--muted);
      font-size: 0.85rem;
      line-height: 1.55;
    }
    a { color: #7dd3fc; }
  </style>
</head>
<body>
  <nav style="max-width:1200px;margin:0 auto;padding:18px 24px 0;"><a href="manufacturers.html">Чарт по производителям →</a></nav>
  <header>
    <h1>Мировые продажи автомобилей</h1>
    <p class="sub">Все новые легковые: обычные ДВС, полные гибриды, подключаемые гибриды и электромобили. Данные за 2025 год и динамика с 2010-го.</p>
  </header>
  <section class="kpis" id="kpis"></section>
  <main>
    <section class="card">
      <h2>Продажи по типу силовой установки, млн шт.</h2>
      <canvas id="stack" height="140"></canvas>
    </section>
    <div class="grid-2">
      <section class="card">
        <h2>Структура 2025</h2>
        <canvas id="donut" height="220"></canvas>
      </section>
      <section class="card">
        <h2>Доля рынка, %</h2>
        <canvas id="share" height="220"></canvas>
      </section>
    </div>
    <div class="grid-2">
      <section class="card">
        <h2>Крупнейшие рынки легковых авто, 2025</h2>
        <canvas id="regions" height="220"></canvas>
      </section>
      <section class="card">
        <h2>Все транспортные средства (OICA), 2025 — 99,8 млн</h2>
        <canvas id="oica" height="220"></canvas>
      </section>
    </div>
  </main>
  <footer>
    Легковые автомобили — Our World in Data / МЭА <em>Global EV Outlook 2026</em> (BEV и PHEV).
    Полные гибриды (HEV без розетки) — оценка: МЭА для 2024 (FHEV+MHEV = 12,5 млн, из них мягкие гибриды 45%) и 4,43 млн HEV Toyota в 2025.
    Мягкие гибриды (48 В) включены в ДВС — так считает МЭА.
    OICA — все новые ТС, включая грузовики и автобусы.
    Прогноз МЭА на 2026: около 23 млн электромобилей (BEV+PHEV), ~29% рынка.
    Файлы: <a href="global-car-sales.png">PNG</a> · <a href="global_car_sales.csv">CSV</a>
  </footer>
  <script>
    const D = __DATA__;
    const kpis = [
      ["Всего легковых, 2025", D.y2025.total.toFixed(1).replace('.', ',') + " млн", "#e2e8f0"],
      ["Электромобили (BEV)", D.y2025.bev.toFixed(1).replace('.', ',') + " млн", "#38bdf8"],
      ["Гибриды PHEV + HEV", (D.y2025.phev + D.y2025.hev).toFixed(1).replace('.', ',') + " млн", "#22c55e"],
      ["Обычные ДВС (+ MHEV)", D.y2025.ice.toFixed(1).replace('.', ',') + " млн", "#64748b"],
    ];
    document.getElementById("kpis").innerHTML = kpis.map(([l,v,c]) =>
      `<div class="kpi"><span><i class="dot" style="background:${c}"></i>${l}</span><b>${v}</b></div>`
    ).join("");

    Chart.defaults.color = "#94a3b8";
    Chart.defaults.borderColor = "#1e293b";
    Chart.defaults.font.family = "Segoe UI, system-ui, sans-serif";

    const stacked = {
      labels: D.years,
      datasets: [
        { label: "ДВС + мягкие гибриды", data: D.ice, backgroundColor: "#64748b", stack: "a" },
        { label: "Полные гибриды (HEV)", data: D.hev, backgroundColor: "#22c55e", stack: "a" },
        { label: "Подключаемые гибриды (PHEV)", data: D.phev, backgroundColor: "#14b8a6", stack: "a" },
        { label: "Электромобили (BEV)", data: D.bev, backgroundColor: "#38bdf8", stack: "a" },
      ]
    };
    new Chart(document.getElementById("stack"), {
      type: "bar",
      data: stacked,
      options: {
        responsive: true,
        plugins: { legend: { position: "bottom" } },
        scales: { x: { stacked: true }, y: { stacked: true, title: { display: true, text: "млн шт." } } }
      }
    });

    const y = D.y2025;
    new Chart(document.getElementById("donut"), {
      type: "doughnut",
      data: {
        labels: [
          `ДВС + MHEV · ${y.ice.toFixed(1)} млн`,
          `HEV · ${y.hev.toFixed(1)} млн`,
          `PHEV · ${y.phev.toFixed(1)} млн`,
          `BEV · ${y.bev.toFixed(1)} млн`,
        ],
        datasets: [{ data: [y.ice, y.hev, y.phev, y.bev], backgroundColor: ["#64748b","#22c55e","#14b8a6","#38bdf8"], borderWidth: 0 }]
      },
      options: { plugins: { legend: { position: "bottom" } }, cutout: "62%" }
    });

    const share = (arr) => arr.map((v, i) => +(100 * v / D.total[i]).toFixed(2));
    new Chart(document.getElementById("share"), {
      type: "line",
      data: {
        labels: D.years,
        datasets: [
          { label: "ДВС + MHEV", data: share(D.ice), borderColor: "#64748b", backgroundColor: "#64748b55", fill: true, tension: 0.25 },
          { label: "HEV", data: share(D.hev), borderColor: "#22c55e", backgroundColor: "#22c55e55", fill: true, tension: 0.25 },
          { label: "PHEV", data: share(D.phev), borderColor: "#14b8a6", backgroundColor: "#14b8a655", fill: true, tension: 0.25 },
          { label: "BEV", data: share(D.bev), borderColor: "#38bdf8", backgroundColor: "#38bdf855", fill: true, tension: 0.25 },
        ]
      },
      options: {
        responsive: true,
        plugins: { legend: { position: "bottom" } },
        scales: { y: { stacked: true, max: 100, ticks: { callback: v => v + "%" } } }
      }
    });

    new Chart(document.getElementById("regions"), {
      type: "bar",
      data: {
        labels: D.regions.map(r => r.name),
        datasets: [
          { label: "Не электро", data: D.regions.map(r => +(r.total - r.ev).toFixed(2)), backgroundColor: "#64748b" },
          { label: "Электро (BEV+PHEV)", data: D.regions.map(r => r.ev), backgroundColor: "#38bdf8" },
        ]
      },
      options: {
        indexAxis: "y",
        plugins: { legend: { position: "bottom" } },
        scales: { x: { stacked: true, title: { display: true, text: "млн шт." } }, y: { stacked: true } }
      }
    });

    new Chart(document.getElementById("oica"), {
      type: "bar",
      data: {
        labels: D.oica.map(r => r.name),
        datasets: [{ label: "Продажи всех ТС", data: D.oica.map(r => r.value), backgroundColor: ["#38bdf8","#818cf8","#22d3ee","#34d399"] }]
      },
      options: { plugins: { legend: { display: false } }, scales: { y: { title: { display: true, text: "млн шт." } } } }
    });
  </script>
</body>
</html>
"""


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    data = series()
    write_csv(data)
    png = render_png(data)
    html = render_html(data)
    y = data["years"][-1]
    print(f"{y} total={data['total'][-1]:.2f} ICE={data['ice'][-1]:.2f} HEV={data['hev'][-1]:.2f} PHEV={data['phev'][-1]:.2f} BEV={data['bev'][-1]:.2f}")
    print("wrote", png, html)


if __name__ == "__main__":
    main()
