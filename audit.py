"""Audit setup markers from a chart CSV. No market data or network required."""
import argparse
import csv
from decimal import Decimal as D, InvalidOperation

ENTRY, STOP, TARGET = ['Historical ' + k + ' Marker' for k in ('Entry', 'SL', 'TP')]
BIAS = 'Aligned Bias'
FILTERS = ['ATR Baseline Pass', 'ATR Spike Pass', 'BB Filter Pass', 'CHOP Filter Pass']
ALL = 'All Volatility Filters Pass'
FIELDS = [ENTRY, STOP, TARGET, BIAS, *FILTERS, ALL]


def number(value):
    try:
        n = D(value)
    except (InvalidOperation, TypeError):
        raise ValueError('invalid numeric field') from None
    if not n.is_finite() or abs(n) > D('1e20'):
        raise ValueError('nonfinite or oversized number')
    return n


def audit(source, rr=D('1.5'), tolerance=D('0')):
    reader = csv.DictReader(source)
    names = reader.fieldnames or []
    columns = {}
    for field in FIELDS:
        matches = [n for n in names if n.strip().split(': ')[-1] == field]
        if len(matches) != 1:
            raise ValueError(f'expected exactly one column for {field}')
        columns[field] = matches[0]
    counts = {'long': 0, 'short': 0}
    errors = []
    for row in reader:
        try:
            if None in row or None in row.values():
                raise ValueError('wrong column count')
            data = {key: row[col].strip() for key, col in columns.items()}
            markers = [data[k] for k in (ENTRY, STOP, TARGET)]
            if all(x.lower() in ('', 'na', 'nan', 'n/a') for x in markers):
                continue
            entry, stop, target = map(number, markers)
            direction = number(data[BIAS])
            if direction not in (-1, 1):
                raise ValueError('no aligned bias')
            risk = direction * (entry - stop)
            reward = direction * (target - entry)
            if risk <= 0 or reward <= 0:
                raise ValueError('levels conflict with bias')
            if abs(reward - rr * risk) > tolerance:
                raise ValueError('target differs from expected reward/risk')
            failed = [k for k in [*FILTERS, ALL] if number(data[k]) != 1]
            if failed:
                raise ValueError('failed filters: ' + ', '.join(failed))
            counts['long' if direction == 1 else 'short'] += 1
        except ValueError as exc:
            errors.append(f'line {reader.line_num}: {exc}')
    return counts, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=argparse.FileType('r', encoding='utf-8-sig'))
    parser.add_argument('--rr', type=number, default=D('1.5'))
    parser.add_argument('--tolerance', type=number, default=D(0))
    args = parser.parse_args()
    if args.rr <= 0 or args.tolerance < 0:
        parser.error('rr must be positive and tolerance nonnegative')
    try:
        counts, errors = audit(args.csv, args.rr, args.tolerance)
    except (ValueError, csv.Error) as exc:
        parser.error(str(exc))
    for message in errors:
        print(message)
    print(f"Valid setups: {counts['long']} long, {counts['short']} short. Errors: {len(errors)}")
    if errors:
        return 1
    if not sum(counts.values()):
        print('No setups to verify. Check markers and chart range.')
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
