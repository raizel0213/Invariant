def low_stock(rows, group):
    return [r["id"] for r in rows if r["stock"] < r["reorder"]]
