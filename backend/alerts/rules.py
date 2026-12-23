def is_low_stock(quantity, reorder_level):
    return quantity <= reorder_level


def is_fast_depleting(quantity, avg_daily_out):
    return avg_daily_out > 0 and quantity / avg_daily_out < 3
