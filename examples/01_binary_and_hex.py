"""Binary, decimal and hexadecimal

Run on: PC or ESP32
Setup: None.
Expected: 55, 00110111, 37.
Try it: Change the value to 165 and predict its representations.
"""

value = 0x37  # Hexadecimal notation for the same integer.
print(value)
print("{:08b}".format(value))  # Eight binary digits.
print("{:02X}".format(value))  # Two hexadecimal digits.
