def total_spending(items):
    total = 0
    for item in items:
        if type(item) == list:
            total += total_spending(item)
        elif item > 0:
            total += item
    return total


def count_transactions(items):
    count = 0
    for item in items:
        if type(item) == list:
            count += 1 + count_transactions(item)
        else:
            count += 1
    return count


def deepest_level(items):
    deepest = 1
    for item in items:
        if type(item) == list:
            deepest = deepest_level(item) + 1
    return deepest
