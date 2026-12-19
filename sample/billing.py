from catalog import rows
from pricing import total

def value():
    return total(rows())
