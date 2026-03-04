from .primitives import decode_uint16, decode_utf8
from .properties import decode_properties
def decode_subscribe(data, index):
    print("Decoding SUBSCRIBE packet...")
    result = {'packet_type': 8, 'packet_type_name': 'SUBSCRIBE'}
    try:
        pid, consumed = decode_uint16(data, index)
        result['packet_id'] = pid
        index += consumed
        props, consumed = decode_properties(data, index)
        result['properties'] = props
        index += consumed
        subscriptions = []
        while index < len(data):
            topic_filter, consumed = decode_utf8(data, index)
            index += consumed
            if index >= len(data):
                break
            options = data[index]
            index += 1
            qos = options & 0x03
            no_local = bool(options & 0x04)
            retain_as_published = bool(options & 0x08)
            retain_handling = (options >> 4) & 0x03
            subscriptions.append({
                'topic_filter': topic_filter,
                'qos': qos,
                'no_local': no_local,
                'retain_as_published': retain_as_published,
                'retain_handling': retain_handling
            })
        result['subscriptions'] = subscriptions
        return result
    except Exception as e:
        result['error'] = str(e)
        return result
