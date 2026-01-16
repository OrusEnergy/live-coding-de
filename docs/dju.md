# DJU (Degree Days / Degrés Jours Unifiés)

## What is DJU?

DJU measures **heating energy needs** based on outdoor temperature. It quantifies how much heating is required to maintain indoor comfort (typically 18°C).

## Formula

For each day:

```
average_temp = (temp_max + temp_min) / 2
DJU = max(0, 18 - average_temp)
```

- **Reference temperature**: 18°C (standard for heating calculations)
- **If average_temp >= 18°C**: DJU = 0 (no heating needed)
- **If average_temp < 18°C**: DJU = difference from 18°C

## Examples

| Day | Temp Max | Temp Min | Average | DJU |
|-----|----------|----------|---------|-----|
| Mon | 12°C | 4°C | 8°C | 10 |
| Tue | 15°C | 9°C | 12°C | 6 |
| Wed | 20°C | 14°C | 17°C | 1 |
| Thu | 25°C | 18°C | 21.5°C | 0 |

## Python Implementation

```python
def compute_dju(temp_max: float, temp_min: float, reference: float = 18.0) -> float:
    """Compute DJU for a single day."""
    average_temp = (temp_max + temp_min) / 2
    return max(0, reference - average_temp)


def compute_dju_period(daily_data: list[dict]) -> float:
    """Compute total DJU for a period."""
    total = 0
    for day in daily_data:
        total += compute_dju(day["temp_max"], day["temp_min"])
    return total
```

## Use Cases

- **Energy consumption forecasting**: Estimate heating needs
- **Building performance**: Compare actual vs expected consumption
- **Billing**: Some energy contracts use DJU for adjustments

## Notes

- Higher DJU = colder day = more heating needed
- Sum DJU over a period to get total heating requirement
- Winter months have high DJU, summer months have ~0
