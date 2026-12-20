# Pakistan's National Grid (NTDC): Business-as-Usual Dispatch with PyPSA

A [PyPSA](https://pypsa.org/) model of Pakistan's national grid operated by NTDC: **127 power plants
and 45.5 GW of capacity**, dispatched at least cost for every hour of 2025.

Built with **Python · PyPSA · HiGHS · pandas**.

> **Status: work in progress.** This is a first version of the model. Plant data, costs and demand
> will be enriched and validated against published sources in later stages, so results should be
> read as indicative.

![Merit order of thermal plants](results/figures/merit_order.png)

## Questions

- What does Pakistan's merit order look like, and which technologies set the price?
- How does the generation mix differ between the summer peak and winter?
- How often is the system priced by expensive RLNG and furnace oil?

## Key results (illustrative demand, 2025)

| Metric | Value |
|---|---|
| Installed capacity | 45.5 GW (127 plants) |
| Demand served | 128.9 TWh |
| Hydro share of generation | **33.6%** |
| Nuclear share | 20.2% |
| Solar + wind share | 13.0% |
| RLNG share | 1.8%, yet it sets the price in **16% of hours** (mostly 5–11 pm) |
| Solar and wind curtailment | 710 GWh (4.1% of available) |

**Findings**
- **Hydro and nuclear form the backbone**: over half of all generation, with local Thar coal next.
- **RLNG is the swing fuel**: it produces under 2% of energy but sets the system price in about one
  hour in six, almost always between 5 pm and 11 pm, in every season, once solar output has faded.
  Every MW of evening peak shaved or shifted avoids the most expensive part of the merit order.
- **Summer and winter look very different**: summer evenings need hydro, coal *and* RLNG; in winter,
  low river flows shift the base to nuclear, coal and gas, while solar covers the midday hours.
- **Imported coal runs at only about 20% capacity factor**, a sign of the overcapacity and
  capacity-payment burden in Pakistan's power sector.

![Dispatch in a summer peak week and a winter week](results/figures/dispatch_summer_vs_winter.png)

![Price duration curve](results/figures/price_duration_curve.png)

The few very high prices come from ramp-rate limits during the steepest evening ramps, and zero
prices from hours when zero-cost hydro and solar are at the margin. Both are features of a linear
dispatch model without unit commitment.

## Data

| Input | Source |
|---|---|
| Plants: capacity, fuel, efficiency, marginal cost, ramp and minimum-load limits | Public sources (`data/generators.csv`) |
| Hourly availability of solar, wind, hydro and bagasse plants | Public sources (`data/availability_profiles_2025.csv`) |
| Hourly demand 2025 | **Synthetic**: NASA POWER temperatures for Lahore, Faisalabad, Multan, Peshawar and Hyderabad, scaled to an illustrative 25 GW peak, plus an illustrative export to K-Electric (`scripts/build_demand.py`) |

> Costs are in the monetary units of the input data. Results illustrate the method and do not
> represent NTDC's actual costs or demand. Harappa Solar had no availability profile in the source
> data and uses the Quaid-e-Azam Solar profile.

## Repository structure

```
├── data/
│   ├── generators.csv                  # 127 plants with costs and technical limits
│   ├── availability_profiles_2025.csv  # hourly availability for solar, wind, hydro, bagasse
│   ├── demand_2025_synthetic.csv       # synthetic demand and KE export
│   ├── carriers.csv
│   └── weather/                        # NASA POWER weather by city
├── notebooks/
│   └── ntdc_bau_dispatch.ipynb         # model, results and figures
├── results/                            # CSV results and figures
├── scripts/
│   └── build_demand.py                 # builds the synthetic demand
└── src/
    └── ntdc_model.py                   # builds the PyPSA network from data/
```

## How to run

```bash
pip install -r requirements.txt
jupyter notebook notebooks/ntdc_bau_dispatch.ipynb
```

## Limitations and next steps

- Single node: no transmission limits between the hydro- and coal-rich north and the wind and load
  centres in the south
- No unit commitment or hydro reservoir optimisation
- Net-metered rooftop solar is modelled as a generator rather than reduced demand
- Next: capacity expansion to 2035 with IGCEP candidate projects, a multi-node grid, and coupling
  with the [K-Electric model](https://github.com/M-Alizai/KE-capacity-expansion-pypsa)

## Author

**Manzoor Ahmed Alizai**, energy systems engineer working on optimisation and AI for the energy transition.
[LinkedIn](https://www.linkedin.com/in/malizai)
