# Мировые продажи автомобилей

Интерактивный чарт и данные по **всем новым легковым автомобилям** в мире: обычные ДВС, полные гибриды, подключаемые гибриды и электромобили.

- [Интерактивный дашборд по типам силовых установок](index.html)
- [Чарт и таблицы по производителям](manufacturers.html) — топ-1 Toyota; отдельные таблицы за 2025 и H1 2026
- [Картинка чарта по типам](global-car-sales.png)
- [Таблица CSV по типам](global_car_sales.csv)

## Что на чарте (2025)

| Тип | Объём | Доля |
| --- | ---: | ---: |
| Обычные ДВС, включая мягкие гибриды (MHEV) | ~56 млн | ~66% |
| Полные гибриды без розетки (HEV) | ~7,5 млн | ~9% |
| Подключаемые гибриды (PHEV) | ~7,2 млн | ~8% |
| Электромобили (BEV) | ~14,0 млн | ~17% |
| **Всего легковых** | **~84,8 млн** | 100% |

Все новые транспортные средства (OICA, включая грузовики и автобусы): **99,8 млн** в 2025 году.

## Производители: топ-1 — Toyota

Отдельные таблицы: [интерактив](manufacturers.html) · PNG [2025](manufacturers-2025.png) · [H1 2026](manufacturers-2026h1.png)

### 2025, полный год

| # | Группа | Страна | Продажи, млн | г/г |
| ---: | --- | --- | ---: | ---: |
| 1 | Toyota | Япония | 11,32 | +4,7% |
| 2 | Volkswagen | Германия | 8,98 | −0,5% |
| 3 | Hyundai Motor Group | Южная Корея | 7,27 | +0,6% |
| 4 | General Motors | США | 6,18 | +3,0% |
| 5 | Stellantis | Нидерланды | 5,48 | +1,3% |
| 6 | BYD | Китай | 4,60 | +7,7% |
| 7 | SAIC | Китай | 4,51 | +12,3% |
| 8 | Ford | США | 4,40 | −1,7% |
| 9 | Geely Holding | Китай | 4,12 | +26,0% |
| 10 | Honda | Япония | 3,52 | −7,5% |

### 2026, январь–июнь (неполный год)

| # | Группа | Страна | Продажи, млн | г/г |
| ---: | --- | --- | ---: | ---: |
| 1 | Toyota | Япония | 5,39 | −2,8% |
| 2 | Volkswagen | Германия | 4,13 | −6,3% |
| 3 | Hyundai Motor Group | Южная Корея | 3,58 | ≈0% |
| 4 | Stellantis | Нидерланды | 2,96 | +11% |
| 5 | General Motors | США | 2,72 | −8,9% |
| 6 | BYD | Китай | 1,81 | −15,7% |
| 7 | Honda | Япония | 1,68 | −3,3%* |
| 8 | Nissan | Япония | 1,51 | −6,7% |
| 9 | Geely Holding | Китай | 1,42 | +1% |
| 10 | Chery | Китай | 1,36 | +7,7% |

\*Honda в H1 2026 — мировое производство (групповая розница не опубликована тем же срезом).

## Источники

- Легковые BEV/PHEV и итог рынка: [Our World in Data](https://ourworldindata.org/electric-car-sales) по [МЭА Global EV Outlook 2026](https://www.iea.org/reports/global-ev-outlook-2026)
- Полные гибриды: оценка по [МЭА «What Next for the Global Car Industry»](https://www.iea.org/reports/what-next-for-the-global-car-industry) (2024: 12,5 млн FHEV+MHEV, из них 45% мягкие гибриды) и продажам Toyota HEV в 2025 (4,43 млн)
- Все ТС по регионам: [OICA, продажи 2025](https://oica.net/auto-industry-growth-shifted-east-in-2025-amid-global-repositioning/)

- Производители 2025: отчёты компаний, сводка CLS ([Paul Tan](https://paultan.org/2026/02/27/toyota-remains-the-worlds-top-selling-automaker-in-2025/), [CarNewsChina](https://carnewschina.com/2026/02/26/three-chinese-automakers-enter-global-top-10-as-2025-sales-rankings-finalized/))
- Производители H1 2026: [Toyota](https://asia.nikkei.com/business/automobiles/toyota-remains-top-global-automaker-in-first-half-sales-for-seventh-year), [Volkswagen Group](https://www.volkswagen-group.com/), полугодовые релизы (Bitauto)

Мягкие гибриды (48 В) учтены в ДВС — так их классифицирует МЭА. Пересборка: `python3 build_charts.py` и `python3 build_manufacturers.py`.
