import struct
from .primitives import encode_remaining_length
def build_mqtt5_unsuback(packet_id, reason_codes, properties=None):
    
    fixed_header_first_byte = 0xB0
    variable_header_pid = struct.pack("!H", packet_id)
    properties_bytes = b""
    if properties:
        prop_payload = b""
        prop_len_bytes = encode_remaining_length(len(prop_payload))
        properties_bytes = prop_len_bytes + prop_payload
    else:
        properties_bytes = b"\x00"
    variable_header = variable_header_pid + properties_bytes
    payload = bytes(reason_codes)
    total_payload = variable_header + payload
    remaining_length = len(total_payload)
    encoded_length = encode_remaining_length(remaining_length)
    packet = bytes([fixed_header_first_byte]) + encoded_length + total_payload
    return packet
    
def send_unsuback_response(conn, packet_id, reason_codes):
    
    print(f"\n[ENCODER] Sending UNSUBACK for PacketID={packet_id}")
    packet = build_mqtt5_unsuback(packet_id, reason_codes)
    conn.sendall(packet)
