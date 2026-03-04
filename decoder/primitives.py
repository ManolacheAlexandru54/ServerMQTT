import struct
def decode_remaining_length(data, index):
    """
    Decode variable length integer per MQTTv5 spec
    Returns: (value, bytes_consumed)
    """
    multiplier = 1
    value = 0
    bytes_consumed = 0
    while True:
        if index + bytes_consumed >= len(data):
            raise ValueError("Malformed Variable Byte Integer")
        encoded_byte = data[index + bytes_consumed]
        bytes_consumed += 1
        value += (encoded_byte & 127) * multiplier
        if (encoded_byte & 128) == 0:
            break
        multiplier *= 128
        if multiplier > 128 * 128 * 128:
            raise ValueError("Variable Byte Integer too large")
    return value, bytes_consumed
def decode_utf8(data, index):
    """
    Decode UTF-8 string with 2-byte length prefix
    Returns: (string, bytes_consumed)
    """
    if index + 2 > len(data):
        raise ValueError("Not enough data for UTF-8 string length")
    length = struct.unpack("!H", data[index:index+2])[0]
    index += 2
    if index + length > len(data):
        raise ValueError("Not enough data for UTF-8 string content")
    s = data[index:index+length].decode('utf-8')
    return s, 2 + length
def decode_uint16(data, index):
    """
    Decode 2-byte unsigned integer
    Returns: (value, bytes_consumed)
    """
    if index + 2 > len(data):
        raise ValueError("Not enough data for uint16")
    value = struct.unpack("!H", data[index:index+2])[0]
    return value, 2
def decode_uint32(data, index):
    """
    Decode 4-byte unsigned integer
    Returns: (value, bytes_consumed)
    """
    if index + 4 > len(data):
        raise ValueError("Not enough data for uint32")
    value = struct.unpack("!I", data[index:index+4])[0]
    return value, 4
def decode_binary_data(data, index):
    """
    Decode binary data with 2-byte length prefix
    Returns: (bytes, bytes_consumed)
    """
    if index + 2 > len(data):
        raise ValueError("Not enough data for binary data length")
    length = struct.unpack("!H", data[index:index+2])[0]
    index += 2
    if index + length > len(data):
        raise ValueError("Not enough data for binary data content")
    b = data[index:index+length]
    return b, 2 + length
