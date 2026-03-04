from .primitives import decode_remaining_length, decode_uint16, decode_uint32, decode_utf8, decode_binary_data
def decode_properties(data, index):
    """
    Decode MQTTv5 properties section
    Returns: (properties_dict, bytes_consumed)
    """
    try:
        if index >= len(data):
            return {}, 0
        prop_len, len_bytes = decode_remaining_length(data, index)
        total_consumed = len_bytes + prop_len
        if prop_len == 0:
            return {}, total_consumed
        current_idx = index + len_bytes
        end_idx = current_idx + prop_len
        props = {}
        while current_idx < end_idx:
            prop_id, id_bytes = decode_remaining_length(data, current_idx)
            current_idx += id_bytes
            if prop_id == 0x11:  
                val, consumed = decode_uint32(data, current_idx)
                props['session_expiry_interval'] = val
                current_idx += consumed
            elif prop_id == 0x21:  
                val, consumed = decode_uint16(data, current_idx)
                props['receive_maximum'] = val
                current_idx += consumed
            elif prop_id == 0x27:  
                val, consumed = decode_uint32(data, current_idx)
                props['maximum_packet_size'] = val
                current_idx += consumed
            elif prop_id == 0x22:  
                val, consumed = decode_uint16(data, current_idx)
                props['topic_alias_maximum'] = val
                current_idx += consumed
            elif prop_id == 0x19:  
                props['request_response_information'] = data[current_idx]
                current_idx += 1
            elif prop_id == 0x17:  
                props['request_problem_information'] = data[current_idx]
                current_idx += 1
            elif prop_id == 0x1F:  
                val, consumed = decode_utf8(data, current_idx)
                props['reason_string'] = val
                current_idx += consumed
            elif prop_id == 0x26:  
                key, k_consumed = decode_utf8(data, current_idx)
                current_idx += k_consumed
                val, v_consumed = decode_utf8(data, current_idx)
                current_idx += v_consumed
                if 'user_properties' not in props:
                    props['user_properties'] = []
                props['user_properties'].append((key, val))
            elif prop_id == 0x15:  
                val, consumed = decode_utf8(data, current_idx)
                props['authentication_method'] = val
                current_idx += consumed
            elif prop_id == 0x16:  
                val, consumed = decode_binary_data(data, current_idx)
                props['authentication_data'] = val.hex() 
                current_idx += consumed
            elif prop_id == 0x01: 
                props['payload_format_indicator'] = data[current_idx]
                current_idx += 1
            elif prop_id == 0x02: 
                val, consumed = decode_uint32(data, current_idx)
                props['message_expiry_interval'] = val
                current_idx += consumed
            elif prop_id == 0x03: 
                val, consumed = decode_utf8(data, current_idx)
                props['content_type'] = val
                current_idx += consumed
            elif prop_id == 0x08: 
                val, consumed = decode_utf8(data, current_idx)
                props['response_topic'] = val
                current_idx += consumed
            elif prop_id == 0x09: 
                val, consumed = decode_binary_data(data, current_idx)
                props['correlation_data'] = val.hex()
                current_idx += consumed
            elif prop_id == 0x0B: 
                val, consumed = decode_remaining_length(data, current_idx)
                if 'subscription_identifier' in props:
                    if isinstance(props['subscription_identifier'], list):
                        props['subscription_identifier'].append(val)
                    else:
                        props['subscription_identifier'] = [props['subscription_identifier'], val]
                else:
                    props['subscription_identifier'] = val
                current_idx += consumed
            elif prop_id == 0x23: 
                val, consumed = decode_uint16(data, current_idx)
                props['topic_alias'] = val
                current_idx += consumed
            elif prop_id == 0x18:  
                val, consumed = decode_uint32(data, current_idx)
                props['will_delay_interval'] = val
                current_idx += consumed
            else:
                print(f"Unknown property ID: 0x{prop_id:02x}")
                break
        return props, total_consumed
    except Exception as e:
        print(f"Error decoding properties: {e}")
        return {'error': f'property_decode_error: {str(e)}'}, 0
