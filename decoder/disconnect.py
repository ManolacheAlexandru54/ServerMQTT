from .properties import decode_properties
def decode_disconnect(data, index):
    print("Decoding DISCONNECT packet...")
    result = {'packet_type': 14, 'packet_type_name': 'DISCONNECT'}
    try:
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
