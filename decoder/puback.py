from .primitives import decode_uint16
from .properties import decode_properties
def decode_puback(data, index):
    print("Decoding PUBACK packet...")
    result = {'packet_type': 4, 'packet_type_name': 'PUBACK'}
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
                index += consumed
        else:
            result['reason_code'] = 0 
        return result
    except Exception as e:
        result['error'] = str(e)
        return result
