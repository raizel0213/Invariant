def rows():
    return [dict(id=f"SKU-{i:02}", group="Tea" if i <= 6 else "Coffee",
                 stock=stock, reorder=5, price=100+i)
            for i, stock in enumerate([1, 4, 0, 5, 8, 9, 3, 2, 9, 0, 7, 5], 1)]
