"""HT15 & HT88: KI-RO deficit hypotheses."""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# HT15:
# U-*34-SI GRA            (header, no qty)
# DU-AROM-A 684
# GRA+L4+L4 570
# *188 KI-RO 400
# (damage)
print('HT15: GRA totals')
# Test 1: 684 + 570 = 1254 ; KI-RO 400 separate
# Test 2: KI-RO 400 = deficit (expected delivery was 684+570+400 = 1654, only got 1254)
# Test 3: KI-RO 400 = total of *188 line items (separate ledger)
print('  684 + 570 = {}'.format(684+570))
print('  684 + 570 + 400 = {}'.format(684+570+400))
print()

# HT88:
# A-DU VIR+KA 20
# RE-ZA 6
# NI KI-KI-NA 7
# KI-RO       (separator)
# KU-PA3-PA3 1
# KA-JU 1
# KU-PA3-NU 1
# PA-JA-RE 1
# SA-MA-RO 1
# DA-TA-RE 1
# KU-RO 6     -> sum of 1+1+1+1+1+1 = 6  CHECK
# Top: 20 + 6 + 7 = 33  ;  KI-RO has no number, separates the two sections
print('HT88: separator KI-RO')
print('  Top: 20+6+7 = {}'.format(20+6+7))
print('  Bottom (post KI-RO): 1+1+1+1+1+1 = 6, KU-RO stated = 6')
