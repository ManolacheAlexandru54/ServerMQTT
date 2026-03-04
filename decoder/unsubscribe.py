from .primitives import decode_uint16, decode_utf8
from .properties import decode_properties
def decode_unsubscribe(data, index):
    print("Decoding UNSUBSCRIBE packet...")
    result = {'packet_type': 10, 'packet_type_name': 'UNSUBSCRIBE'}
    try:
        pid, consumed = decode_uint16(data, index)
        result['packet_id'] = pid
        index += consumed
        props, consumed = decode_properties(data, index)
        result['properties'] = props
        index += consumed
        topic_filters = []
        while index < len(data):
            tf, consumed = decode_utf8(data, index)
            topic_filters.append(tf)
            index += consumed
        result['topic_filters'] = topic_filters
        return result
    except Exception as e:
        result['error'] = str(e)
        return result
