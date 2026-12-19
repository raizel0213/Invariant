from catalog import rows
from filters import low_stock

def restock():
    return low_stock(rows(), "Tea")
