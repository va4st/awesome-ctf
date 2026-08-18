#!/usr/bin/env python3
"""Charts and tables of global automaker group sales: full year 2025 vs H1 2026."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent

# Group wholesale/retail as reported by the companies (and CLS compilation).
# Units are millions of vehicles (cars + light trucks; Toyota also includes Hino).
SALES_2025 = [
    {"rank": 1, "name": "Toyota", "name_ru": "Toyota", "country": "Япония",
     "brands": "Toyota, Lexus, Daihatsu, Hino", "sales": 11.322575, "prev": 10.821, "yoy": 4.65},
    {"rank": 2, "name": "Volkswagen", "name_ru": "Volkswagen", "country": "Германия",
     "brands": "VW, Audi, Škoda, Porsche, SEAT, CUPRA", "sales": 8.983978, "prev": 9.037, "yoy": -0.51},
    {"rank": 3, "name": "Hyundai", "name_ru": "Hyundai Motor Group", "country": "Южная Корея",
     "brands": "Hyundai, Kia, Genesis", "sales": 7.272453, "prev": 7.231, "yoy": 0.60},
    {"rank": 4, "name": "General Motors", "name_ru": "General Motors", "country": "США",
     "brands": "Chevrolet, Buick, Cadillac, GMC", "sales": 6.183928, "prev": 6.001, "yoy": 3.03},
    {"rank": 5, "name": "Stellantis", "name_ru": "Stellantis", "country": "Нидерланды",
     "brands": "Peugeot, Jeep, Fiat, Citroën, Opel, Ram", "sales": 5.48, "prev": 5.415, "yoy": 1.27},
    {"rank": 6, "name": "BYD", "name_ru": "BYD", "country": "Китай",
     "brands": "BYD, Denza, Yangwang, Fang Cheng Bao", "sales": 4.602436, "prev": 4.272, "yoy": 7.72},
    {"rank": 7, "name": "SAIC", "name_ru": "SAIC", "country": "Китай",
     "brands": "Roewe, MG, IM, Wuling (СП)", "sales": 4.5075, "prev": 4.013, "yoy": 12.33},
    {"rank": 8, "name": "Ford", "name_ru": "Ford", "country": "США",
     "brands": "Ford, Lincoln", "sales": 4.40, "prev": 4.475, "yoy": -1.68},
    {"rank": 9, "name": "Geely", "name_ru": "Geely Holding", "country": "Китай",
     "brands": "Geely, Volvo, Zeekr, Lynk & Co", "sales": 4.116321, "prev": 3.266, "yoy": 26.03},
    {"rank": 10, "name": "Honda", "name_ru": "Honda", "country": "Япония",
     "brands": "Honda, Acura", "sales": 3.521905, "prev": 3.809, "yoy": -7.53},
]

# January–June 2026, company announcements compiled in mid-2026.
# Honda figure is worldwide production (sales not published as a group total).
SALES_2026H1 = [
    {"rank": 1, "name": "Toyota", "name_ru": "Toyota", "country": "Япония",
     "brands": "Toyota, Lexus, Daihatsu, Hino", "sales": 5.390484, "yoy": -2.8, "note": ""},
    {"rank": 2, "name": "Volkswagen", "name_ru": "Volkswagen", "country": "Германия",
     "brands": "VW, Audi, Škoda, Porsche и др.", "sales": 4.125683, "yoy": -6.3, "note": ""},
    {"rank": 3, "name": "Hyundai", "name_ru": "Hyundai Motor Group", "country": "Южная Корея",
     "brands": "Hyundai, Kia, Genesis", "sales": 3.579, "yoy": 0.0, "note": "около нуля г/г"},
    {"rank": 4, "name": "Stellantis", "name_ru": "Stellantis", "country": "Нидерланды",
     "brands": "Peugeot, Jeep, Fiat, Citroën, Ram", "sales": 2.958, "yoy": 11.0, "note": ""},
    {"rank": 5, "name": "General Motors", "name_ru": "General Motors", "country": "США",
     "brands": "Chevrolet, Buick, Cadillac, GMC", "sales": 2.721, "yoy": -8.9, "note": ""},
    {"rank": 6, "name": "BYD", "name_ru": "BYD", "country": "Китай",
     "brands": "BYD, Denza, Yangwang, Fang Cheng Bao", "sales": 1.809, "yoy": -15.7, "note": ""},
    {"rank": 7, "name": "Honda", "name_ru": "Honda", "country": "Япония",
     "brands": "Honda, Acura", "sales": 1.679637, "yoy": -3.3, "note": "мировое производство, не розница"},
    {"rank": 8, "name": "Nissan", "name_ru": "Nissan", "country": "Япония",
     "brands": "Nissan, Infiniti", "sales": 1.506, "yoy": -6.7, "note": ""},
    {"rank": 9, "name": "Geely", "name_ru": "Geely Holding", "country": "Китай",
     "brands": "Geely, Lynk & Co, Zeekr", "sales": 1.423, "yoy": 1.0, "note": "сводка без Volvo"},
    {"rank": 10, "name": "Chery", "name_ru": "Chery", "country": "Китай",
     "brands": "Chery, Omoda, Jaecoo, Exeed", "sales": 1.358, "yoy": 7.7, "note": ""},
]

PALETTE = [
    "#fbbf24", "#38bdf8", "#34d399", "#818cf8", "#fb7185",
    "#22d3ee", "#a78bfa", "#94a3b8", "#4ade80", "#60a5fa",
]


def fmt(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def yoy_label(v: float | None, extra: str = "") -> str:
    if extra and v == 0:
        return extra
    if v is None:
        return "—"
    sign = "+" if v > 0 else ""
    return f"{sign}{fmt(v, 1)}%"


def write_csv(rows: list[dict], path: Path, period: str) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "group", "country", "brands", "sales_million", "yoy_pct", "period", "note"])
        for r in rows:
            w.writerow([
                r["rank"], r["name"], r["country"], r["brands"],
                round(r["sales"], 6), r.get("yoy", ""),
                period, r.get("note", ""),
            ])


def bar_colors(n: int) -> list[str]:
    cols = PALETTE[:n]
    cols[0] = "#f59e0b"
    return cols


def render_one_chart(rows: list[dict], title: str, subtitle: str, outfile: Path) -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "figure.facecolor": "#070b14",
        "savefig.facecolor": "#070b14",
        "text.color": "#e2e8f0",
    })
    fig, ax = plt.subplots(figsize=(14.5, 8.6), dpi=150)
    fig.subplots_adjust(left=0.22, right=0.97, top=0.82, bottom=0.10)
    names = [f"{r['rank']}. {r['name_ru']}" for r in reversed(rows)]
    values = [r["sales"] for r in reversed(rows)]
    colors = list(reversed(bar_colors(len(rows))))
    y = range(len(rows))
    bars = ax.barh(list(y), values, color=colors, height=0.72)
    ax.set_yticks(list(y))
    ax.set_yticklabels(names, fontsize=12)
    ax.set_xlabel("млн автомобилей", color="#cbd5e1")
    ax.set_facecolor("#0b1220")
    ax.tick_params(colors="#cbd5e1")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.xaxis.grid(True, color="#1e293b", linewidth=0.8)
    ax.set_axisbelow(True)
    xmax = max(values) * 1.18
    ax.set_xlim(0, xmax)
    for bar, row in zip(bars, reversed(rows)):
        yoy = yoy_label(row.get("yoy"), row.get("note", ""))
        ax.text(
            bar.get_width() + xmax * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{fmt(row['sales'])} млн  ·  {yoy}",
            va="center",
            fontsize=10,
            color="#e2e8f0",
        )
    fig.suptitle(title, fontsize=22, fontweight="bold", color="#f8fafc", y=0.96)
    fig.text(0.5, 0.905, subtitle, ha="center", fontsize=12, color="#94a3b8")
    leader = rows[0]
    fig.text(
        0.5,
        0.86,
        f"Топ-1: {leader['name_ru']}  ·  {fmt(leader['sales'])} млн  ·  {leader['country']}",
        ha="center",
        fontsize=13,
        color="#fbbf24",
        fontweight="bold",
    )
    fig.savefig(outfile)
    plt.close(fig)


def render_combined(outfile: Path) -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "figure.facecolor": "#070b14",
        "savefig.facecolor": "#070b14",
        "text.color": "#e2e8f0",
    })
    fig = plt.figure(figsize=(16.2, 18.4), dpi=145)
    fig.suptitle(
        "Мировые продажи по автопроизводителям\nтоп-1 — Toyota",
        fontsize=24,
        fontweight="bold",
        color="#f8fafc",
        y=0.985,
        linespacing=1.2,
    )
    fig.text(
        0.5,
        0.948,
        "Группы компаний, млн шт.  ·  отдельные таблицы за полный 2025 и январь–июнь 2026",
        ha="center",
        fontsize=12,
        color="#94a3b8",
    )

    gs = fig.add_gridspec(3, 1, height_ratios=[1.05, 1.05, 0.22], hspace=0.28, left=0.20, right=0.97, top=0.91, bottom=0.04)

    def draw(ax, rows, heading):
        names = [f"{r['rank']}. {r['name_ru']}" for r in reversed(rows)]
        values = [r["sales"] for r in reversed(rows)]
        colors = list(reversed(bar_colors(len(rows))))
        y = range(len(rows))
        bars = ax.barh(list(y), values, color=colors, height=0.72)
        ax.set_yticks(list(y))
        ax.set_yticklabels(names, fontsize=11)
        ax.set_title(heading, loc="left", fontsize=14, color="#f1f5f9", pad=8)
        ax.set_xlabel("млн шт.", color="#cbd5e1")
        ax.set_facecolor("#0b1220")
        ax.tick_params(colors="#cbd5e1")
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.xaxis.grid(True, color="#1e293b")
        ax.set_axisbelow(True)
        xmax = max(values) * 1.22
        ax.set_xlim(0, xmax)
        for bar, row in zip(bars, reversed(rows)):
            ax.text(
                bar.get_width() + xmax * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{fmt(row['sales'])}",
                va="center",
                fontsize=10,
                color="#e2e8f0",
            )

    ax1 = fig.add_subplot(gs[0])
    draw(ax1, SALES_2025, "2025, полный год")
    ax2 = fig.add_subplot(gs[1])
    draw(ax2, SALES_2026H1, "2026, январь–июнь (неполный год)")

    note_ax = fig.add_subplot(gs[2])
    note_ax.axis("off")
    note_ax.add_patch(
        FancyBboxPatch((0.0, 0.05), 1.0, 0.9, boxstyle="round,pad=0.02,rounding_size=0.02",
                       transform=note_ax.transAxes, facecolor="#111827", edgecolor="#334155")
    )
    note_ax.text(
        0.02,
        0.5,
        "Источники 2025: отчёты компаний, сводка CLS (Paul Tan / CarNewsChina).\n"
        "Источники H1 2026: Toyota, Volkswagen Group H1 report, сводки официальных релизов (Bitauto).\n"
        "Honda в H1 2026 — мировое производство. Цифры групп включают дочерние бренды; СП иногда считаются дважды у разных групп.",
        transform=note_ax.transAxes,
        va="center",
        fontsize=10,
        color="#94a3b8",
    )
    fig.savefig(outfile)
    plt.close(fig)


def table_html(rows: list[dict], period_note: str) -> str:
    body = []
    for r in rows:
        yoy = yoy_label(r.get("yoy"), r.get("note", ""))
        yoy_cls = "up" if (r.get("yoy") or 0) > 0 else ("down" if (r.get("yoy") or 0) < 0 else "flat")
        top = " class=\"top\"" if r["rank"] == 1 else ""
        note = f"<div class=\"tiny\">{r['note']}</div>" if r.get("note") else ""
        body.append(
            f"<tr{top}><td>{r['rank']}</td><td><strong>{r['name_ru']}</strong>"
            f"<div class=\"tiny\">{r['brands']}</div>{note}</td>"
            f"<td>{r['country']}</td><td class=\"num\">{fmt(r['sales'])}</td>"
            f"<td class=\"num {yoy_cls}\">{yoy}</td></tr>"
        )
    return f"""
    <p class="period">{period_note}</p>
    <div class="table-wrap">
    <table>
      <thead><tr><th>#</th><th>Группа</th><th>Страна</th><th>Продажи, млн</th><th>г/г</th></tr></thead>
      <tbody>
        {''.join(body)}
      </tbody>
    </table>
    </div>"""


def render_html() -> None:
    payload = {"y2025": SALES_2025, "y2026h1": SALES_2026H1}
    html = HTML.replace("__DATA__", json.dumps(payload, ensure_ascii=False))
    html = html.replace("__TABLE_2025__", table_html(
        SALES_2025, "Полный календарный 2025 год. Топ-10 групп по мировым продажам."
    ))
    html = html.replace("__TABLE_2026__", table_html(
        SALES_2026H1, "Неполный 2026: январь–июнь. Сопоставимый топ-10 по опубликованным итогам H1."
    ))
    (ROOT / "manufacturers.html").write_text(html, encoding="utf-8")


HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Продажи по производителям — 2025 и H1 2026</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg: #070b14; --card: #0f172a; --line: #1e293b; --text: #e2e8f0; --muted: #94a3b8; --gold: #fbbf24;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(1200px 600px at 10% -10%, #12203a 0%, var(--bg) 55%);
      color: var(--text);
    }
    a { color: #7dd3fc; }
    nav { max-width: 1200px; margin: 0 auto; padding: 18px 24px 0; color: var(--muted); }
    header { padding: 20px 24px 8px; max-width: 1200px; margin: 0 auto; }
    h1 { margin: 0 0 8px; font-size: clamp(1.5rem, 3vw, 2.3rem); letter-spacing: -0.03em; }
    .sub { color: var(--muted); max-width: 820px; line-height: 1.5; }
    .leader {
      max-width: 1200px; margin: 16px auto; padding: 0 24px;
    }
    .leader .box {
      background: linear-gradient(90deg, #1d1403, var(--card));
      border: 1px solid #854d0e; border-radius: 16px; padding: 16px 20px;
    }
    .leader b { color: var(--gold); font-size: 1.35rem; }
    main { max-width: 1200px; margin: 0 auto 48px; padding: 0 24px; display: grid; gap: 22px; }
    .card { background: var(--card); border: 1px solid var(--line); border-radius: 18px; padding: 18px; }
    h2 { margin: 0 0 6px; font-size: 1.15rem; }
    .period { color: var(--muted); margin: 0 0 12px; font-size: 0.92rem; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    @media (max-width: 980px) { .grid-2 { grid-template-columns: 1fr; } }
    table { width: 100%; border-collapse: collapse; font-size: 0.95rem; }
    th, td { text-align: left; padding: 9px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
    th { color: var(--muted); font-weight: 600; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; }
    tr.top td { background: #1c1408; }
    .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
    .up { color: #4ade80; } .down { color: #fb7185; } .flat { color: var(--muted); }
    .tiny { color: var(--muted); font-size: 0.78rem; margin-top: 2px; }
    .table-wrap { overflow-x: auto; }
    footer { max-width: 1200px; margin: 0 auto 40px; padding: 0 24px; color: var(--muted); font-size: 0.85rem; line-height: 1.55; }
  </style>
</head>
<body>
  <nav><a href="index.html">← по типам силовых установок</a></nav>
  <header>
    <h1>Чарт продаж по производителям</h1>
    <p class="sub">Кто продаёт больше всех в мире. Две отдельные таблицы: полный 2025 год и неполный 2026 (январь–июнь).</p>
  </header>
  <section class="leader">
    <div class="box">
      <div>Мировой топ-1 продаж</div>
      <b>Toyota</b> — 11,32 млн за 2025 год и 5,39 млн за первое полугодие 2026. Второе место в обоих периодах занимает Volkswagen.
    </div>
  </section>
  <main>
    <section class="card">
      <h2>Таблица 1. Полный 2025 год</h2>
      __TABLE_2025__
      <canvas id="c2025" height="280"></canvas>
    </section>
    <section class="card">
      <h2>Таблица 2. Неполный 2026 — январь–июнь</h2>
      __TABLE_2026__
      <canvas id="c2026" height="280"></canvas>
    </section>
  </main>
  <footer>
    2025: отчёты компаний, сводка CLS (Paul Tan, CarNewsChina). H1 2026: Toyota (5 390 484), Volkswagen Group (4 125 683),
    остальные — официальные полугодовые релизы. Honda в H1 2026 указана по мировому производству.
    CSV: <a href="manufacturers_2025.csv">2025</a> · <a href="manufacturers_2026h1.csv">H1 2026</a>.
    PNG: <a href="manufacturers-2025.png">2025</a> · <a href="manufacturers-2026h1.png">H1 2026</a>.
  </footer>
  <script>
    const D = __DATA__;
    Chart.defaults.color = "#94a3b8";
    Chart.defaults.borderColor = "#1e293b";
    Chart.defaults.font.family = "Segoe UI, system-ui, sans-serif";
    const colors = ["#f59e0b","#38bdf8","#34d399","#818cf8","#fb7185","#22d3ee","#a78bfa","#94a3b8","#4ade80","#60a5fa"];
    function bars(id, rows, label) {
      new Chart(document.getElementById(id), {
        type: "bar",
        data: {
          labels: rows.map(r => r.name_ru),
          datasets: [{ label, data: rows.map(r => r.sales), backgroundColor: colors }]
        },
        options: {
          indexAxis: "y",
          plugins: { legend: { display: false } },
          scales: { x: { title: { display: true, text: "млн шт." } } }
        }
      });
    }
    bars("c2025", D.y2025, "2025");
    bars("c2026", D.y2026h1, "H1 2026");
  </script>
</body>
</html>
"""


def main() -> None:
    write_csv(SALES_2025, ROOT / "manufacturers_2025.csv", "2025 full year")
    write_csv(SALES_2026H1, ROOT / "manufacturers_2026h1.csv", "2026 Jan-Jun")
    render_one_chart(
        SALES_2025,
        "Мировые продажи автогрупп, 2025",
        "Полный год  ·  топ-10 производителей  ·  отчёты компаний / CLS",
        ROOT / "manufacturers-2025.png",
    )
    render_one_chart(
        SALES_2026H1,
        "Мировые продажи автогрупп, 2026 H1",
        "Январь–июнь 2026  ·  неполный год  ·  официальные полугодовые итоги",
        ROOT / "manufacturers-2026h1.png",
    )
    render_combined(ROOT / "manufacturers.png")
    render_html()
    print("top1 2025", SALES_2025[0]["name"], SALES_2025[0]["sales"])
    print("top1 2026h1", SALES_2026H1[0]["name"], SALES_2026H1[0]["sales"])


if __name__ == "__main__":
    main()
