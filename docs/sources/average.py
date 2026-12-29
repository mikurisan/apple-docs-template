"""Compute the mean of a series of readings."""


def average(readings):
    if not readings:
        raise ValueError("At least one reading is required")
    return sum(readings) / len(readings)


if __name__ == "__main__":
    print(average([12, 14, 16]))
