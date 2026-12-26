# Answer table

The code runs after the Load and Clean cells of `zippto_night_owl.ipynb`.

## Q1. Delivered orders

**Answer:** 316981

```python
q1 = len(orders)
q1
```

## Q2. Net GMV by city

**Answer:** {'Bengaluru': 32123771.74, 'Mumbai': 29164027.49, 'Gurugram': 17017372.66, 'Hyderabad': 16815852.52}

```python
q2 = new.groupby("city")["gmv"].sum() - ref.groupby("city")["refund"].sum()
q2 = q2.sort_values(ascending=False).round(2)
q2
```

## Q3. Night share of orders (%)

**Answer:** 16.89

```python
q3 = round((new["daypart"] == "night").mean() * 100, 2)
q3
```

## Q4. Average order value

**Answer:** {'day': 575.3, 'night': 475.08}

```python
q4 = new.groupby("daypart")["gmv"].mean().round(2)
q4
```

## Q5. On-time %

**Answer:** {'day': 66.58, 'night': 80.31}

```python
new["on_time"] = new["delivered_minutes"] <= new["promised_minutes"]
q5 = (new.groupby("daypart")["on_time"].mean() * 100).round(2)
q5
```

## Q6. Contribution margin per order

**Answer:** {'day': 97.17, 'night': -21.52}

```python
new = new.merge(rider, on="hour")

# 22% margin on goods + delivery fee - rider cost - packaging (Rs 7)
new["margin"] = (0.22 * (new["gmv"] - new["discount"]) + new["delivery_fee"]
                 - new["rider_cost_per_order"] - 7)

# night store cost: Rs 2300 per night-enabled store per night
nights = (orders["time"].max() - pd.Timestamp("2026-09-28")).days + 1
store_cost = stores[stores["night_enabled"]].groupby("city").size() * nights * 2300

total = new.groupby("daypart")["margin"].sum()
total["night"] -= store_cost.sum()
q6 = (total / new.groupby("daypart").size()).round(2)
q6
```

## Q7. Margin per night order by city (worst first)

**Answer:** {'Hyderabad': -52.14, 'Gurugram': -50.65, 'Mumbai': -9.41, 'Bengaluru': -1.77}

```python
night = new[new["daypart"] == "night"]
q7 = (night.groupby("city")["margin"].sum() - store_cost) / night.groupby("city").size()
q7 = q7.sort_values().round(2)
q7
```

## Q8. Night repeat rate (%)

**Answer:** 85.72

```python
counts = orders[orders["daypart"] == "night"]["customer_id"].value_counts()
q8 = round((counts >= 2).mean() * 100, 2)
q8
```

## Q9. Refund rate (%)

**Answer:** {'day': 1.81, 'night': 2.72}

```python
q9 = (ref.groupby("daypart")["refund"].sum() / new.groupby("daypart")["gmv"].sum() * 100).round(2)
q9
```

## Q10. Duplicate rows removed

**Answer:** 3702

```python
q10 = len(raw) - raw["order_id"].nunique()
q10
```

## Q11. Raw rows in UTC

**Answer:** 102224

```python
q11 = int(utc.sum())
q11
```

## Q12. Night orders per user

**Answer:** {'control': 0.6501, 'free_delivery': 0.7467, 'lift_pct': 14.85}

```python
night_counts = new[new["daypart"] == "night"]["customer_id"].value_counts()
users["night_orders"] = users["customer_id"].map(night_counts).fillna(0)
q12 = users.groupby("experiment_group")["night_orders"].mean()
lift = float(round((q12["free_delivery"] / q12["control"] - 1) * 100, 2))
print(q12.round(4))
print("Lift %:", lift)
```
