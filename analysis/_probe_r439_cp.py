import unicodedata as u
for cp in (0x1076B, 0x10101, 0x10100):
    print(hex(cp), repr(chr(cp)), u.name(chr(cp), "NO NAME"))
