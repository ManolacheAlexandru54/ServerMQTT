import struct
from .primitives import encode_remaining_length
def build_mqtt5_suback(packet_id, reason_codes, properties=None):
 
    fixed_header_first_byte = 0x90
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
def send_suback_response(conn, packet_id, subscriptions):
    print(f"\n[ENCODER] Sending SUBACK for PacketID={packet_id}")
    reason_codes = []
    for sub in subscriptions:
        qos = sub.get('qos', 0)
        if qos > 2: qos = 2 
        reason_codes.append(qos)
    packet = build_mqtt5_suback(packet_id, reason_codes)
    print(f"[ENCODER] SUBACK packet: {packet.hex()}")
    conn.sendall(packet)
