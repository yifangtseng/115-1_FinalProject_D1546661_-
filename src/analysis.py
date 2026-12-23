def recursive_sum(values):
    """使用遞迴計算數值總和。"""

    if len(values) == 0:
        return 0

    if len(values) == 1:
        return values[0]

    mid = len(values) // 2

    return (
        recursive_sum(values[:mid])
        + recursive_sum(values[mid:])
    )


def get_values(records, key):
    """取得指定感測器的數值。"""

    values = []

    for row in records:
        try:
            values.append(float(row[key]))

        except (ValueError, TypeError, KeyError):
            continue

    return values


def statistics(values):
    """計算平均值、最大值與最小值。"""

    if len(values) == 0:
        return None

    total = recursive_sum(values)

    return {
        "avg": total / len(values),
        "max": max(values),
        "min": min(values)
    }