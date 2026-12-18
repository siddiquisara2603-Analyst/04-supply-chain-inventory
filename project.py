import numpy as np
import pandas as pd
from common import clean, inject_errors, safe_div
CONFIG={"title":"Supply Chain & Inventory Data Engineering","subtitle":"Inventory snapshots, supplier lead times and demand monitoring","fact_file":"stock.csv","dim_file":"products.csv","key":"snapshot_id","filter":"warehouse","chart":"Latest inventory value by supplier (USD)"}
def generate():
    rng=np.random.default_rng(45)
    nsku=60
    d=pd.DataFrame({"sku_id":np.arange(401,401+nsku),"supplier":rng.choice(["Supplier A","Supplier B","Supplier C","Supplier D"],nsku),"unit_cost":rng.uniform(5,100,nsku).round(2)})
    rows=[]
    for sku in d.sku_id:
        for wh in ["North","South","West"]:
            stock=int(rng.integers(20,101))
            for day in range(14):
                sold=min(stock,int(rng.integers(0,16))); received=int(rng.choice([0,0,0,20,40])); stock=stock-sold+received
                rows.append([len(rows)+1,sku,pd.Timestamp("2025-12-01")+pd.Timedelta(days=day),wh,stock,sold,received,int(rng.integers(2,12)) if received else None])
    f=pd.DataFrame(rows,columns=["snapshot_id","sku_id","snapshot_date","warehouse","on_hand","units_sold","units_received","lead_days"])
    return inject_errors(f,"snapshot_id","sku_id"),d
def prepare(f,d):
    a,r,q=clean(f,d,"snapshot_id","sku_id","snapshot_date",["on_hand","units_sold","units_received","lead_days"],lambda x:{"invalid_units":x[["on_hand","units_sold","units_received"]].isna().any(axis=1)|x[["on_hand","units_sold","units_received"]].lt(0).any(axis=1),"invalid_receipt_lead_time":(x.units_received.gt(0)&(x.lead_days.isna()|x.lead_days.lt(0)))|(x.units_received.eq(0)&x.lead_days.notna()),"duplicate_snapshot_grain":x.duplicated(["sku_id","warehouse","snapshot_date"],keep="first")})
    a["stock_value"]=a.on_hand*a.unit_cost
    a["cogs"]=a.units_sold*a.unit_cost
    return a,r,q
def analyze(a):
    latest=a[a.snapshot_date.eq(a.snapshot_date.max())]
    daily=a.groupby("snapshot_date").agg(inventory_value=("stock_value","sum"),cogs=("cogs","sum"),units_sold=("units_sold","sum")).reset_index()
    turns=safe_div(daily.cogs.sum(),daily.inventory_value.mean())
    supplier=latest.groupby("supplier").agg(inventory_value=("stock_value","sum"),units_on_hand=("on_hand","sum")).reset_index()
    lead=a.groupby("supplier").agg(receipts=("lead_days","count"),avg_lead_days=("lead_days","mean")).reset_index()
    warehouses=latest.groupby("warehouse").agg(inventory_value=("stock_value","sum"),units_on_hand=("on_hand","sum")).reset_index()
    stockouts=latest[latest.on_hand.eq(0)][["sku_id","supplier","warehouse","on_hand"]]
    return [{"label":"Latest stock value","value":round(float(latest.stock_value.sum()),2),"unit":" USD"},{"label":"Units sold (period)","value":int(a.units_sold.sum())},{"label":"Stockout SKU-sites","value":len(stockouts)},{"label":"Period turnover","value":round(turns,2),"unit":"x"},{"label":"Avg receipt lead time","value":round(float(a.lead_days.mean()),2) if a.lead_days.notna().any() else 0,"unit":" d"}],supplier[["supplier","inventory_value"]].rename(columns={"supplier":"label","inventory_value":"value"}),{"daily_inventory":daily.round(2),"supplier_stock":supplier.round(2),"supplier_lead_time":lead.round(2),"warehouse_stock":warehouses.round(2),"stockouts":stockouts}
def verify(t,a,sql,reports):
    t.assertAlmostEqual(float(sql.latest_stock_value.iloc[0]),float(reports["supplier_stock"].inventory_value.sum()),places=1)
    t.assertEqual(int(sql.units_sold.iloc[0]),int(a.units_sold.sum()))
    ordered=a.sort_values("snapshot_date")
    prev=ordered.groupby(["sku_id","warehouse"]).on_hand.shift()
    valid=prev.notna()
    t.assertTrue((prev[valid]-ordered.loc[valid,"units_sold"]+ordered.loc[valid,"units_received"]).eq(ordered.loc[valid,"on_hand"]).all())
