"""Verify HT123+124a sub-totals: OLIV sub-rows + KI-RO + KU-RO."""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Sub-rows from HT123+124a:
# KI-TA-I  OLIV 31      *308 8 1/4    KI-RO 1.3   -> commitment OLIV 31, delivered *308 8.25, missing 1.3?
# PU-VIN   OLIV 31 1/2  *308 8 3/4    KI-RO .3
# SA-RU    OLIV 16      *308 4+1/6    KI-RO 3/4
# DA-TU    OLIV 15      *308 4 1/4    KI-RO 3/4
# Then KU-RO OLIV 93 1/2  -> sum OLIV rows = 31+31.5+16+15 = 93.5  CHECK
# Then *308 (sub-divider), KU-RO 25 1/6
# Then KI-RO 6   -> grand deficit total
import math

oliv = [31, 31.5, 16, 15]
star308 = [8 + 0.25, 8 + 0.75, 4 + 1/6, 4 + 0.25]
kiro = [1 + 0.3, 0.3, 0.75, 0.75]
print('OLIV rows: {} sum={}'.format(oliv, sum(oliv)))
print('KU-RO OLIV stated: 93 1/2 = 93.5')
print('Diff: {}'.format(sum(oliv) - 93.5))
print()
print('*308 rows: {} sum={}'.format(star308, sum(star308)))
print('KU-RO *308 stated: 25 1/6 ~= {}'.format(25 + 1/6))
print('Diff: {}'.format(sum(star308) - (25 + 1/6)))
print()
print('KI-RO rows: {} sum={}'.format(kiro, sum(kiro)))
print('Final KI-RO stated: 6')
print('Diff (final KI-RO vs sum of sub-KI-RO): {}'.format(sum(kiro) - 6))
print()
# Now another test: per-row, is OLIV = *308 + KI-RO?
print('Per-row arithmetic: OLIV vs (*308 + KI-RO)')
for o, s, k in zip(oliv, star308, kiro):
    print('  OLIV={} *308={} KI-RO={} *308+KI-RO={} OLIV-({}*+KI-RO)={}'.format(
        o, s, k, s + k, '308', o - s - k))

# Alternative: OLIV - *308 = KI-RO?
print()
print('Per-row: OLIV - *308 = KI-RO?')
for o, s, k in zip(oliv, star308, kiro):
    print('  {} - {} = {}    stated KI-RO = {}    diff={}'.format(
        o, s, o - s, k, (o - s) - k))
