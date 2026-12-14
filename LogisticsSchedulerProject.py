"""Greedy Logistics Driver Scheduler (using greedy algorithms activity selection and profit-per-mile selection).

Load is a list of tuples --> tuples construction : (origin, destination, start, finish, miles, profit).
"""

import time


def _validate_loads(loads):
    for origin, destination, start, finish, miles, profit in loads:
        if start >= finish:
            raise ValueError(
                f"Load from {origin!r} to {destination!r} must finish after it starts."
            )
        if miles <= 0:
            raise ValueError(
                f"Load from {origin!r} to {destination!r} must have positive mileage."
            )


def _sort_loads(loads, field, descending=False):
    ordered = loads[:]
    for i in range(1, len(ordered)):
        current = ordered[i]
        j = i - 1
        while j >= 0:
            if descending:
                should_move = ordered[j][field] < current[field]
            else:
                should_move = ordered[j][field] > current[field]
            if not should_move:
                break
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current
    return ordered


def _sort_by_profit_per_mile(loads):
    ordered = loads[:]
    for i in range(1, len(ordered)):
        current = ordered[i]
        current_rate = current[5] / current[4]
        j = i - 1
        while j >= 0:
            previous_rate = ordered[j][5] / ordered[j][4]
            if previous_rate >= current_rate:
                break
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current
    return ordered


def select_by_earliest_finish(loads):
    """this function selects the most amount of non-overlapping loads with the earliest finish."""
    _validate_loads(loads)
    selected = []
    last_finish = float("-inf")

    for load in _sort_loads(loads, 3):
        if load[2] >= last_finish:
            selected.append(load)
            last_finish = load[3]

    return selected


def select_by_profit(loads):
    """IT SELECTS loads greedily with the highest profit per mile first.

   
    """
    _validate_loads(loads)
    selected = []

    for load in _sort_by_profit_per_mile(loads):
        compatible = True
        for chosen in selected:
            if load[3] > chosen[2] and load[2] < chosen[3]:
                compatible = False
                break
        if load[5] > 0 and compatible:
            selected.append(load)

    return _sort_loads(selected, 2)


def print_schedule(title, loads):
    print(f"\n{title}")
    if not loads:
        print("  No loads selected.")
        return

    for origin, destination, start, finish, miles, profit in loads:
        print(
            f"  {origin} -> {destination}: {start:g}-{finish:g} hours, "
            f"{miles:g} miles, ${profit:,.2f} profit "
            f"(${profit / miles:,.2f}/mile)"
        )
    print(f"  Loads delivered: {len(loads)}")
    total_miles = sum(load[4] for load in loads)
    total_profit = sum(load[5] for load in loads)
    print(f"  Total miles: {total_miles:g}")
    print(f"  Total profit: ${total_profit:,.2f}")
    print(f"  Average profit per mile: ${total_profit / total_miles:,.2f}")


def _make_benchmark_loads(count):
    loads = []
    for i in range(count):
        start = (count - i) * 2
        miles = i + 1
        profit = miles * (i + 1)
        loads.append(
            (f"Origin {i}", f"Destination {i}", start, start + 1, miles, profit)
        )
    return loads


def benchmark():
    sizes = [100, 500, 1000, 2000]
    repeats = 3

    print("\nBenchmark (average time over 3 runs)")
    print("Loads | Activity selection | Profit per mile")
    for count in sizes:
        loads = _make_benchmark_loads(count)

        start_time = time.perf_counter()
        for _ in range(repeats):
            select_by_earliest_finish(loads)
        activity_ms = (time.perf_counter() - start_time) * 1000 / repeats

        start_time = time.perf_counter()
        for _ in range(repeats):
            select_by_profit(loads)
        profit_ms = (time.perf_counter() - start_time) * 1000 / repeats

        print(f"{count:5} | {activity_ms:17.2f} ms | {profit_ms:14.2f} ms")


def main():
    # Times are hours from the start of the driver's shift.
    loads = [
        ("Northside", "Downtown", 0, 2, 40, 180),
        ("Airport", "Warehouse", 1, 4, 80, 420),
        ("Downtown", "Lakeside", 2, 3.5, 35, 250),
        ("Warehouse", "Market", 3.5, 5, 30, 220),
        ("Lakeside", "Harbor", 4, 7, 60, 500),
        ("Market", "Northside", 5, 6, 20, 160),
        ("Harbor", "Airport", 7, 9, 45, 300),
    ]

    print("Logistics Driver Scheduler")
    print("Times are hours from the start of the shift.")
    print_schedule(
        "Activity selection (earliest finish first)",
        select_by_earliest_finish(loads),
    )
    print_schedule(
        "Profit greedy (highest profit per mile first)",
        select_by_profit(loads),
    )
   
    benchmark()


if __name__ == "__main__":
    main()
