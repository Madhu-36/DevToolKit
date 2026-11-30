"""Cron expression parser — explain and preview cron schedules."""

import sys
from datetime import datetime, timedelta


FIELD_NAMES = ['minute', 'hour', 'day_of_month', 'month', 'day_of_week']
FIELD_RANGES = {
    'minute': (0, 59),
    'hour': (0, 23),
    'day_of_month': (1, 31),
    'month': (1, 12),
    'day_of_week': (0, 6),  # 0 = Sunday
}

MONTH_NAMES = {
    1: 'January', 2: 'February', 3: 'March', 4: 'April',
    5: 'May', 6: 'June', 7: 'July', 8: 'August',
    9: 'September', 10: 'October', 11: 'November', 12: 'December'
}

DAY_NAMES = {
    0: 'Sunday', 1: 'Monday', 2: 'Tuesday', 3: 'Wednesday',
    4: 'Thursday', 5: 'Friday', 6: 'Saturday'
}

# Common presets
PRESETS = {
    '@yearly':   '0 0 1 1 *',
    '@annually': '0 0 1 1 *',
    '@monthly':  '0 0 1 * *',
    '@weekly':   '0 0 * * 0',
    '@daily':    '0 0 * * *',
    '@midnight': '0 0 * * *',
    '@hourly':   '0 * * * *',
}


def parse_cron(expression: str) -> str:
    """Parse a cron expression and return a human-readable explanation."""
    output = []

    # Check for presets
    if expression.lower() in PRESETS:
        output.append(f"Preset:     {expression}")
        expression = PRESETS[expression.lower()]
        output.append(f"Expands to: {expression}")
        output.append("")

    fields = expression.strip().split()
    if len(fields) != 5:
        return f"❌ Invalid cron: Expected 5 fields, got {len(fields)}\n   Format: minute hour day_of_month month day_of_week"

    output.append(f"Expression: {expression}")
    output.append(f"{'─' * 50}")
    output.append("")

    # Field breakdown
    output.append("📋 Field Breakdown:")
    output.append(f"  {'Field':<15s} {'Value':<10s} {'Meaning'}")
    output.append(f"  {'─' * 45}")

    descriptions = []
    for i, (field_val, field_name) in enumerate(zip(fields, FIELD_NAMES)):
        meaning = _explain_field(field_val, field_name)
        output.append(f"  {field_name:<15s} {field_val:<10s} {meaning}")
        descriptions.append(meaning)

    output.append("")

    # Human summary
    output.append("📖 Human-Readable:")
    output.append(f"  {_build_summary(fields)}")

    output.append("")

    # Next 5 runs (approximate)
    output.append("🕐 Next 5 Approximate Runs:")
    next_runs = _get_next_runs(fields, count=5)
    for run in next_runs:
        output.append(f"  → {run.strftime('%Y-%m-%d %H:%M (%A)')}")

    return "\n".join(output)


def _explain_field(value: str, field_name: str) -> str:
    """Explain a single cron field."""
    low, high = FIELD_RANGES[field_name]

    if value == '*':
        return f"Every {field_name.replace('_', ' ')}"
    elif value.startswith('*/'):
        step = value[2:]
        return f"Every {step} {field_name.replace('_', ' ')}(s)"
    elif '-' in value and '/' not in value:
        parts = value.split('-')
        return f"From {_format_value(parts[0], field_name)} to {_format_value(parts[1], field_name)}"
    elif ',' in value:
        parts = value.split(',')
        formatted = [_format_value(p, field_name) for p in parts]
        return f"At {', '.join(formatted)}"
    else:
        return f"At {_format_value(value, field_name)}"


def _format_value(value: str, field_name: str) -> str:
    """Format a cron field value with names where applicable."""
    try:
        num = int(value)
        if field_name == 'month' and num in MONTH_NAMES:
            return MONTH_NAMES[num]
        elif field_name == 'day_of_week' and num in DAY_NAMES:
            return DAY_NAMES[num]
    except ValueError:
        pass
    return value


def _build_summary(fields: list) -> str:
    """Build a human-readable summary of the cron expression."""
    minute, hour, dom, month, dow = fields

    parts = []

    # Time
    if minute == '0' and hour == '0':
        parts.append("At midnight")
    elif minute == '0' and hour == '12':
        parts.append("At noon")
    elif minute == '0' and hour != '*':
        parts.append(f"At {hour}:00")
    elif minute != '*' and hour != '*':
        parts.append(f"At {hour}:{minute.zfill(2)}")
    elif minute.startswith('*/'):
        parts.append(f"Every {minute[2:]} minutes")
    elif hour.startswith('*/'):
        parts.append(f"Every {hour[2:]} hours")
    else:
        parts.append("Every minute")

    # Day of week
    if dow != '*':
        if ',' in dow:
            days = [DAY_NAMES.get(int(d), d) for d in dow.split(',')]
            parts.append(f"on {', '.join(days)}")
        elif dow in [str(i) for i in range(7)]:
            parts.append(f"on {DAY_NAMES.get(int(dow), dow)}")

    # Day of month
    if dom != '*':
        parts.append(f"on day {dom} of the month")

    # Month
    if month != '*':
        if ',' in month:
            months = [MONTH_NAMES.get(int(m), m) for m in month.split(',')]
            parts.append(f"in {', '.join(months)}")
        elif month in [str(i) for i in range(1, 13)]:
            parts.append(f"in {MONTH_NAMES.get(int(month), month)}")

    return " ".join(parts)


def _get_next_runs(fields: list, count: int = 5) -> list:
    """Get approximate next run times (simplified — minute/hour accuracy)."""
    minute_f, hour_f, dom_f, month_f, dow_f = fields
    runs = []
    current = datetime.now().replace(second=0, microsecond=0)

    for _ in range(count * 1440):  # Check up to count*1440 minutes ahead
        current += timedelta(minutes=1)

        if _matches_field(current.minute, minute_f, 'minute') and \
           _matches_field(current.hour, hour_f, 'hour') and \
           _matches_field(current.day, dom_f, 'day_of_month') and \
           _matches_field(current.month, month_f, 'month') and \
           _matches_field(current.weekday(), dow_f, 'day_of_week', python_weekday=True):
            runs.append(current)
            if len(runs) >= count:
                break

    return runs


def _matches_field(value: int, field: str, field_name: str, python_weekday: bool = False) -> bool:
    """Check if a value matches a cron field."""
    if python_weekday:
        # Python: Monday=0, Cron: Sunday=0
        value = (value + 1) % 7

    if field == '*':
        return True
    elif field.startswith('*/'):
        step = int(field[2:])
        return value % step == 0
    elif '-' in field:
        parts = field.split('-')
        return int(parts[0]) <= value <= int(parts[1])
    elif ',' in field:
        return value in [int(v) for v in field.split(',')]
    else:
        return value == int(field)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        expr = " ".join(sys.argv[1:])
        print(parse_cron(expr))
    else:
        print("Usage: python cron_parser.py <cron_expression>")
        print("\nExamples:")
        print("  python cron_parser.py '*/5 * * * *'")
        print("  python cron_parser.py '0 9 * * 1-5'")
        print("  python cron_parser.py '0 0 1 * *'")
        print("  python cron_parser.py @daily")
