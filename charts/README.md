# Мировые продажи автомобилей

Интерактивный чарт и данные по **всем новым легковым автомобилям** в мире: обычные ДВС, полные гибриды, подключаемые гибриды и электромобили.

- [Интерактивный дашборд](index.html)
- [Картинка чарта](global-car-sales.png)
- [Таблица CSV](global_car_sales.csv)

## Что на чарте (2025)

| Тип | Объём | Доля |
| --- | ---: | ---: |
| Обычные ДВС, включая мягкие гибриды (MHEV) | ~56 млн | ~66% |
| Полные гибриды без розетки (HEV) | ~7,5 млн | ~9% |
| Подключаемые гибриды (PHEV) | ~7,2 млн | ~8% |
| Электромобили (BEV) | ~14,0 млн | ~17% |
| **Всего легковых** | **~84,8 млн** | 100% |

Все новые транспортные средства (OICA, включая грузовики и автобусы): **99,8 млн** в 2025 году.

## Источники

- Легковые BEV/PHEV и итог рынка: [Our World in Data](https://ourworldindata.org/electric-car-sales) по [МЭА Global EV Outlook 2026](https://www.iea.org/reports/global-ev-outlook-2026)
- Полные гибриды: оценка по [МЭА «What Next for the Global Car Industry»](https://www.iea.org/reports/what-next-for-the-global-car-industry) (2024: 12,5 млн FHEV+MHEV, из них 45% мягкие гибриды) и продажам Toyota HEV в 2025 (4,43 млн)
- Все ТС по регионам: [OICA, продажи 2025](https://oica.net/auto-industry-growth-shifted-east-in-2025-amid-global-repositioning/)

Мягкие гибриды (48 В) учтены в ДВС — так их классифицирует МЭА. Пересборка: `python3 build_charts.py`.
