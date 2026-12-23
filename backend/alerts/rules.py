def is_low_stock(quantity, reorder_level):
    return quantity <= reorder_level


def is_fast_depleting(quantity, expected_out_next_3_days):
    return expected_out_next_3_days > 0 and quantity < expected_out_next_3_days
