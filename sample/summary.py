import inventory
import billing

def overview():
    return inventory.restock(), billing.value()
