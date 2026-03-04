from .primitives import decode_utf8
from .properties import decode_properties
def decode_connect(data, index):
    print("Decoding CONNECT packet...")
    result = {'packet_type': 1, 'packet_type_name': 'CONNECT'}
    try:
        proto_name, consumed = decode_utf8(data, index)
        result['protocol_name'] = proto_name
        index += consumed
        if index >= len(data):
            result['error'] = 'packet_too_short_protocol_level'
            return result
        result['protocol_level'] = data[index]
        index += 1
        if index >= len(data):
            result['error'] = 'packet_too_short_connect_flags'
            return result
        flags = data[index]
        result['connect_flags'] = flags
        result['clean_start'] = bool(flags & 0x02)
        result['will_flag'] = bool(flags & 0x04)
        result['will_qos'] = (flags >> 3) & 0x03
        result['will_retain'] = bool(flags & 0x20)
        result['password_flag'] = bool(flags & 0x40)
        result['username_flag'] = bool(flags & 0x80)
        index += 1
        if index + 2 > len(data):
            result['error'] = 'packet_too_short_keep_alive'
            return result
        import struct
        result['keep_alive'] = struct.unpack("!H", data[index:index+2])[0]
        index += 2
        if result.get('protocol_level') == 5:
            props, consumed = decode_properties(data, index)
            result['properties'] = props
            index += consumed
        client_id, consumed = decode_utf8(data, index)
        result['client_id'] = client_id
        index += consumed
        if result['will_flag']:
            if result.get('protocol_level') == 5:
                will_props, consumed = decode_properties(data, index)
                result['will_properties'] = will_props
                index += consumed
            will_topic, consumed = decode_utf8(data, index)
            result['will_topic'] = will_topic
            index += consumed
            if index + 2 > len(data):
                result['error'] = 'packet_too_short_will_payload_len'
                return result
            w_len = struct.unpack("!H", data[index:index+2])[0]
            index += 2
            if index + w_len > len(data):
                 result['error'] = 'packet_too_short_will_payload'
                 return result
            result['will_payload'] = data[index:index+w_len]
            try:
                result['will_payload_text'] = result['will_payload'].decode('utf-8')
            except:
                result['will_payload_text'] = result['will_payload'].hex()
            index += w_len
        if result['username_flag']:
            username, consumed = decode_utf8(data, index)
            result['username'] = username
            index += consumed
        if result['password_flag']:
            if index + 2 > len(data):
                result['error'] = 'packet_too_short_password_len'
                return result
            p_len = struct.unpack("!H", data[index:index+2])[0]
            index += 2
            if index + p_len > len(data):
                 result['error'] = 'packet_too_short_password'
                 return result
            result['password'] = data[index:index+p_len]
            try:
                result['password_text'] = result['password'].decode('utf-8')
            except:
                result['password_text'] = result['password'].hex()
            index += p_len
        return result
    except Exception as e:
        print(f"Error decoding CONNECT: {e}")
        import traceback
        traceback.print_exc()
        result['error'] = str(e)
        return result
