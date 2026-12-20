"""Build a single-node PyPSA dispatch model of Pakistan's NTDC system from the CSVs in data/."""

import pathlib

import pandas as pd
import pypsa

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"


def load_inputs(data=DATA):
    return {
        "generators": pd.read_csv(data / "generators.csv").set_index("name"),
        "carriers": pd.read_csv(data / "carriers.csv"),
        "profiles": pd.read_csv(data / "availability_profiles_2025.csv", parse_dates=["snapshot"]).set_index("snapshot"),
        "demand": pd.read_csv(data / "demand_2025_synthetic.csv", parse_dates=["snapshot"]).set_index("snapshot"),
    }


def build_network(inputs):
    gens, profiles, demand = inputs["generators"], inputs["profiles"], inputs["demand"]
    n = pypsa.Network()
    n.set_snapshots(profiles.index)
    n.add("Bus", "NGC")
    for _, c in inputs["carriers"].iterrows():
        if c["name"] != "AC":
            n.add("Carrier", c["name"])

    for load in demand.columns:                       # national demand and export to K-Electric
        n.add("Load", load, bus="NGC", p_set=demand[load].values)

    for name, g in gens.iterrows():
        attrs = dict(
            bus="NGC", carrier=g.carrier, p_nom=g.p_nom, marginal_cost=g.marginal_cost,
            efficiency=g.efficiency, p_min_pu=g.p_min_pu,
        )
        if name in profiles.columns:                 # hourly availability (solar, wind, hydro, bagasse)
            attrs["p_max_pu"] = (profiles[name] * g.p_max_pu).values
        else:
            attrs["p_max_pu"] = g.p_max_pu
        if not pd.isna(g.ramp_limit_up):
            attrs["ramp_limit_up"] = g.ramp_limit_up
            attrs["ramp_limit_down"] = g.ramp_limit_down
        n.add("Generator", name, **attrs)
    return n
