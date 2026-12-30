# Fare calculation, from the diagram:
# Fare = Base + (km * rate) + (min * rate) + surge + tax - discount
BASE_FARE = 50.0
PER_KM = 12.0
PER_MINUTE = 2.0
TAX_RATE = 0.05   # 5%


def calculate_fare(km, minutes, surge=0.0, discount=0.0):
    subtotal = BASE_FARE + (km * PER_KM) + (minutes * PER_MINUTE) + surge
    tax = subtotal * TAX_RATE
    total = subtotal + tax - discount
    return round(max(total, 0), 2)
