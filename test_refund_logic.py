from datetime import datetime, time, timedelta
import math

def calculate_refund(start_date_str, now_str):
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
    now = datetime.strptime(now_str, "%Y-%m-%d %H:%M")
    
    pickup_time = datetime.combine(start_date, time(9, 0))
    # In real code we use timezone.make_aware, but for math we can use naive
    
    time_diff = pickup_time - now
    hours_diff = time_diff.total_seconds() / 3600
    
    refund_percentage = 0
    if hours_diff > 24:
        refund_percentage = 100
    elif hours_diff > 12:
        refund_percentage = 75
    elif hours_diff > 6:
        refund_percentage = 50
    else:
        refund_percentage = 0
        
    return refund_percentage, hours_diff

# Test Case 1: > 24h before (Pickup tomorrow 9 AM, Now today 8 AM)
res1, h1 = calculate_refund("2026-04-07", "2026-04-06 08:00")
print(f"Test 1 (25h before): {res1}% refund ({h1}h)")

# Test Case 2: 12-24h before (Pickup tomorrow 9 AM, Now today 8 PM)
res2, h2 = calculate_refund("2026-04-07", "2026-04-06 20:00")
print(f"Test 2 (13h before): {res2}% refund ({h2}h)")

# Test Case 3: 6-12h before (Pickup tomorrow 9 AM, Now tomorrow 1 AM)
res3, h3 = calculate_refund("2026-04-07", "2026-04-07 01:00")
print(f"Test 3 (8h before): {res3}% refund ({h3}h)")

# Test Case 4: < 6h before (Pickup 9 AM, Now 5 AM)
res4, h4 = calculate_refund("2026-04-07", "2026-04-07 05:00")
print(f"Test 4 (4h before): {res4}% refund ({h4}h)")
