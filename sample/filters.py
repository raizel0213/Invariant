def low_stock(rows, group):
    return [r["id"] for r in rows if r["group"] == group and r["stock"] < r["reorder"]]
