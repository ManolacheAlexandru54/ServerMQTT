from .properties import decode_properties
def decode_auth(data, index):
    print("Decoding AUTH packet...")
    result = {'packet_type': 15, 'packet_type_name': 'AUTH'}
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
