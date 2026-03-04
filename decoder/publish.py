from .primitives import decode_utf8, decode_uint16
from .properties import decode_properties
def decode_publish(data, index):
    print("Decoding PUBLISH packet...")
    result = {'packet_type': 3, 'packet_type_name': 'PUBLISH'}
    try:
        fixed_header = data[0]
        result['dup'] = bool(fixed_header & 0x08)
        qos = (fixed_header >> 1) & 0x03
        result['qos'] = qos
        result['retain'] = bool(fixed_header & 0x01)
        topic, consumed = decode_utf8(data, index)
        result['topic'] = topic
        index += consumed
        if qos > 0:
            pid, consumed = decode_uint16(data, index)
            result['packet_id'] = pid
            index += consumed
        props, consumed = decode_properties(data, index)
        result['properties'] = props
        index += consumed
        result['payload'] = data[index:]
        try:
            result['payload_text'] = result['payload'].decode('utf-8')
        except:
            result['payload_text'] = result['payload'].hex()
        return result
    except Exception as e:
        result['error'] = str(e)
        return result
