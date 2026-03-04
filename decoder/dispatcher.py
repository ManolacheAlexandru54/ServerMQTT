from .connect import decode_connect
from .publish import decode_publish
from .puback import decode_puback
from .pubrec import decode_pubrec
from .pubrel import decode_pubrel
from .pubcomp import decode_pubcomp
from .subscribe import decode_subscribe
from .unsubscribe import decode_unsubscribe
from .pingreq import decode_pingreq
from .disconnect import decode_disconnect
from .auth import decode_auth
from .utils import get_packet_type_name
def decode_mqtt_packet(data):
    if not data or len(data) < 2:
        return {'error': 'empty_or_too_short_packet'}
    first_byte = data[0]
    packet_type = (first_byte >> 4) & 0x0F
    multiplier = 1
    value = 0
    bytes_consumed = 0
    idx = 1
    while True:
        if idx >= len(data):
            return {'error': 'malformed_remaining_length'}
        encoded_byte = data[idx]
        bytes_consumed += 1
        idx += 1
        value += (encoded_byte & 127) * multiplier
        if (encoded_byte & 128) == 0:
            break
        multiplier *= 128
        if multiplier > 128 * 128 * 128:
            return {'error': 'remaining_length_too_large'}
    var_header_index = idx
    if packet_type == 1:
        return decode_connect(data, var_header_index)
    elif packet_type == 3:
        return decode_publish(data, var_header_index)
    elif packet_type == 4:
        return decode_puback(data, var_header_index)
    elif packet_type == 5:
        return decode_pubrec(data, var_header_index)
    elif packet_type == 6:
        return decode_pubrel(data, var_header_index)
    elif packet_type == 7:
        return decode_pubcomp(data, var_header_index)
    elif packet_type == 8:
        return decode_subscribe(data, var_header_index)
    elif packet_type == 10:
        return decode_unsubscribe(data, var_header_index)
    elif packet_type == 12:
        return decode_pingreq(data, var_header_index)
    elif packet_type == 14:
        return decode_disconnect(data, var_header_index)
    elif packet_type == 15:
        return decode_auth(data, var_header_index)
    else:
        return {
            'error': f'unknown_packet_type_{packet_type}',
            'packet_type': packet_type,
            'packet_type_name': get_packet_type_name(packet_type)
        }

