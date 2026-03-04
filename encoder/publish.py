import struct
from .primitives import encode_remaining_length, encode_utf8_string
def build_mqtt5_publish(topic, payload, qos=0, retain=False, dup=False, packet_id=None, properties=None):
    flags = 0x00
    if dup: flags |= 0x08
    if qos == 1: flags |= 0x02
    if qos == 2: flags |= 0x04
    if retain: flags |= 0x01
    fixed_header_byte = 0x30 | flags
    variable_header = encode_utf8_string(topic)
    if qos > 0:
        if packet_id is None:
            raise ValueError("Packet ID required for QoS > 0")
        variable_header += struct.pack("!H", packet_id)
    properties_bytes = b""
    if properties:
        prop_len_bytes = encode_remaining_length(0)
        properties_bytes = prop_len_bytes
    else:
        properties_bytes = b"\x00"
    variable_header += properties_bytes
    if isinstance(payload, str):
        payload_bytes = payload.encode('utf-8')
    else:
        payload_bytes = payload
    full_payload = variable_header + payload_bytes
    remaining_length = len(full_payload)
    encoded_length = encode_remaining_length(remaining_length)
    packet = bytes([fixed_header_byte]) + encoded_length + full_payload
    return packet
def send_publish_message(conn, topic, payload, qos=0, retain=False, packet_id=None):
    print(f"\n[ENCODER] Sending PUBLISH to topic='{topic}'")
    packet = build_mqtt5_publish(topic, payload, qos, retain, packet_id=packet_id)
    conn.sendall(packet)
