from .primitives import decode_uint16
from .properties import decode_properties
def decode_pubrel(data, index):
    print("Decoding PUBREL packet...")
    result = {'packet_type': 6, 'packet_type_name': 'PUBREL'}
    try:
        pid, consumed = decode_uint16(data, index)
        result['packet_id'] = pid
        index += consumed
        if index < len(data):
            result['reason_code'] = data[index]
            index += 1
            if index < len(data):
                props, consumed = decode_properties(data, index)
                result['properties'] = props
        else:
            result['reason_code'] = 0
        return result
    except Exception as e:
        result['error'] = str(e)
        return result
