import json
import summary
from catalog import rows

ids, amount = summary.overview()
print(json.dumps({"rows": rows(), "checks": [
    {"name": "Tea replenishment", "rule": "filter", "where": {"group": "Tea"},
     "below": ["stock", "reorder"], "actual": ids, "module": "filters.py"},
    {"name": "Inventory value", "rule": "sum", "fields": ["stock", "price"],
     "actual": amount, "module": "pricing.py"},
    {"name": "Catalog identity", "rule": "unique", "field": "id", "module": "catalog.py"},
    {"name": "Stock floor", "rule": "range", "field": "stock", "min": 0, "module": "inventory.py"}
]}, indent=2))
