import struct
from .primitives import encode_remaining_length, encode_utf8_string
def build_mqtt5_connack(session_present=False, reason_code=0, properties=None):
    fixed_header_first_byte = 0x20
    conn_ack_flags = 0x01 if session_present else 0x00
    connect_reason_code = reason_code
    variable_header_fixed = struct.pack("!BB", conn_ack_flags, connect_reason_code)
    properties_bytes = b""
    if properties:
        prop_payload = b""
        prop_len_bytes = encode_remaining_length(len(prop_payload))
        properties_bytes = prop_len_bytes + prop_payload
    else:
        properties_bytes = b"\x00"
    variable_header = variable_header_fixed + properties_bytes
    remaining_length = len(variable_header)
    encoded_length = encode_remaining_length(remaining_length)
    packet = bytes([fixed_header_first_byte]) + encoded_length + variable_header
    return packet
def send_connack_response(conn, client_id, connect_flags):
    print(f"\n[ENCODER] Sending CONNACK for ClientID={client_id}")
    session_present = False
    packet = build_mqtt5_connack(session_present=session_present, reason_code=0x00)
    print(f"[ENCODER] CONNACK packet: {packet.hex()}")
    conn.sendall(packet)
