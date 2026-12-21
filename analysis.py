"""Core analytics for the Nassau Candy shipping-route study."""
import pandas as pd, numpy as np

FACTORY_MAP = {
 "Wonka Bar - Nutty Crunch Surprise":"Lot's O' Nuts","Wonka Bar - Fudge Mallows":"Lot's O' Nuts",
 "Wonka Bar -Scrumdiddlyumptious":"Lot's O' Nuts","Wonka Bar - Milk Chocolate":"Wicked Choccy's",
 "Wonka Bar - Triple Dazzle Caramel":"Wicked Choccy's","Laffy Taffy":"Sugar Shack","SweeTARTS":"Sugar Shack",
 "Nerds":"Sugar Shack","Fun Dip":"Sugar Shack","Fizzy Lifting Drinks":"Sugar Shack",
 "Everlasting Gobstopper":"Secret Factory","Hair Toffee":"The Other Factory",
 "Lickable Wallpaper":"Secret Factory","Wonka Gum":"Secret Factory","Kazookles":"The Other Factory"}
FACTORY_COORDS = {"Lot's O' Nuts":(32.881893,-111.768036),"Wicked Choccy's":(32.076176,-81.088371),
 "Sugar Shack":(48.11914,-96.18115),"Secret Factory":(41.446333,-90.565487),"The Other Factory":(35.1175,-89.971107)}

def load(path="nassau.csv"):
    df = pd.read_csv(path, encoding="utf-8-sig")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%d-%m-%Y", errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%d-%m-%Y", errors="coerce")
    df = df.dropna(subset=["Order Date","Ship Date"]).drop_duplicates("Row ID")
    df["Lead Time"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df = df[df["Lead Time"] >= 0].copy()
    for c in ["State/Province","Region","City","Ship Mode"]:
        df[c] = df[c].astype(str).str.strip()
    df["Factory"] = df["Product Name"].map(FACTORY_MAP)
    df = df.dropna(subset=["Factory"])
    df["Route"] = df["Factory"] + " → " + df["State/Province"]
    df["Region Route"] = df["Factory"] + " → " + df["Region"]
    return df

def route_table(df, by="Route", threshold=None, min_orders=30):
    thr = threshold if threshold is not None else df["Lead Time"].quantile(0.75)
    g = df.groupby(by).agg(Orders=("Row ID","count"), AvgLead=("Lead Time","mean"),
        StdLead=("Lead Time","std"), Sales=("Sales","sum"), Profit=("Gross Profit","sum"))
    g["DelayFreq"] = df.assign(d=df["Lead Time"]>thr).groupby(by)["d"].mean()*100
    lo, hi = g["AvgLead"].min(), g["AvgLead"].max()
    g["EfficiencyScore"] = 100*(hi-g["AvgLead"])/(hi-lo) if hi>lo else 100.0   # min-max normalised, 100 = fastest
    g = g[g["Orders"]>=min_orders].sort_values("AvgLead").reset_index()
    return g

def state_table(df, threshold=None, min_orders=20):
    t = route_table(df, by="State/Province", threshold=threshold, min_orders=min_orders)
    return t

def mode_table(df):
    g = df.groupby("Ship Mode").agg(Orders=("Row ID","count"), AvgLead=("Lead Time","mean"),
        StdLead=("Lead Time","std"), AvgSales=("Sales","mean"), AvgCost=("Cost","mean"), Profit=("Gross Profit","sum"), Sales=("Sales","sum"))
    g["Margin%"] = 100*g["Profit"]/g["Sales"]
    return g.reset_index().sort_values("AvgLead")
