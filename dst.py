import time

def check_dst():
    """Check if current UTC time falls within US Eastern DST."""
    now = time.localtime()
    year, month, mday = now[0], now[1], now[2]

    if month > 3 and month < 11:
        return True
    if month < 3 or month > 11:
        return False

    # March: DST starts 2nd Sunday at 2am
    if month == 3:
        mar1_wday = time.mktime((year, 3, 1, 0, 0, 0, 0, 0))
        mar1_wday = time.localtime(mar1_wday)[6]  # 0=Mon, 6=Sun
        first_sun = 1 + (6 - mar1_wday) % 7
        second_sun = first_sun + 7
        return mday >= second_sun

    # November: DST ends 1st Sunday at 2am
    if month == 11:
        nov1_wday = time.mktime((year, 11, 1, 0, 0, 0, 0, 0))
        nov1_wday = time.localtime(nov1_wday)[6]
        first_sun = 1 + (6 - nov1_wday) % 7
        return mday < first_sun

    return False

