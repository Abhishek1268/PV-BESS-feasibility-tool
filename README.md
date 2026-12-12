# PV-BESS Feasibility Tool

Interactive techno-economic model for a commercial rooftop PV system with an LFP battery, built in Python and Streamlit.

**Live dashboard:** https://pv-bess-feasibility.streamlit.app

## What it does
- Merges three real 2023 datasets into one clean hourly file (8,760 rows)
- Simulates hourly dispatch: PV first, battery charge and discharge with temperature-derated C-rate and CC-CV taper, grid arbitrage in cheap hours
- Calculates a 20-year cash flow with NPV, IRR and payback, including inverter (year 12) and battery (year 15) replacement

## Data sources
- Building load: OpenEI reference medium office profile
- PV generation: PVGIS, Ansbach (49.3 N, 10.57 E), 100 kWp, 30 degree tilt, south facing
- Prices: SMARD German day-ahead spot prices 2023, plus a 0.15 EUR/kWh retail markup

## System assumptions
- PV: 100 kWp, CAPEX 90,000 EUR
- Battery: 200 kWh LFP, 50 kW, usable SoC 15 to 90%, CAPEX 80,000 EUR (C-rate 0.25C)
- Discount rate 5%, electricity price inflation 3% per year, lifetime 20 years
- Battery degradation: 2% capacity loss per year (linear), replacement in year 15

## Results on the 2023 data
- Annual savings: 22,183 EUR (50.5% below the grid-only bill)
- Self-sufficiency: 59.0%
- NPV: NPV: 114,520 EUR, IRR: 11.6%, simple payback: 8.6 years
- 20-year net cash profit: 299,462 EUR before tax (nominal)

## Limitations
- The OpenEI building profile is a US (Colorado) reference building. It was scaled to 25% to fit the system size (about 175 MWh per year), so the load shape is illustrative and not a measured German site.
- CAPEX, O&M, markup and feed-in values are assumptions, not quotes.
- One year of data is repeated for 20 years, with only price inflation applied. Battery degradation is a simple linear 2% per year. PV module degradation is not included, and the EV and V2B part is not modelled yet.
- The EV and V2B part is not modelled yet, and its CAPEX is excluded.
- Savings are calculated against a grid-only bill at spot price plus markup, so they depend strongly on that tariff assumption.

## Project structure
- `notebooks/`: data cleaning and merging, simulation engine and financial model
- `data/processed/`: cleaned hourly master file
- `results/`: simulation and financial outputs read by the dashboard
- `app.py`: Streamlit dashboard

## Run locally
    pip install -r requirements.txt
    streamlit run app.py

## Author
Abhishekkumar Prakashkumar Panchal, M.Eng. Smart Energy Systems, Hochschule Ansbach, Germany
- Email: abhishekpanchal3041@gmail.com
- LinkedIn: https://www.linkedin.com/in/abhishekkumar-prakashkumar-panchal
- GitHub: https://github.com/Abhishek1268