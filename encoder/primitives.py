import struct
def encode_remaining_length(value):
    encoded_bytes = bytearray()
    while True:
        encoded_byte = value % 128
        value //= 128
        if value > 0:
            encoded_byte |= 128
        encoded_bytes.append(encoded_byte)
        if value == 0:
            break
    return bytes(encoded_bytes)
def encode_utf8_string(s):
    encoded = s.encode('utf-8')
    return struct.pack("!H", len(encoded)) + encoded
