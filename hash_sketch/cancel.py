"""Weighted decrement of a bounded frequency summary."""


def decrement(table, amount):
    for key, remaining in tuple(table.items()):
        if remaining <= amount:
            del table[key]
        else:
            table[key] = remaining - amount
