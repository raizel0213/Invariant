def total(items):
    return sum(r["price"] * r["stock"] for r in items)
