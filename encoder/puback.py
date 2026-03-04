import struct
from .primitives import encode_remaining_length
def build_mqtt5_puback(packet_id, reason_code=0x00, properties=None):
    fixed_header_first_byte = 0x40
    variable_header_pid = struct.pack("!H", packet_id)
    var_part = b""
    if reason_code == 0x00 and not properties:
        var_part = variable_header_pid
    else:
        var_part = variable_header_pid + bytes([reason_code])
        if properties:
            prop_len_bytes = encode_remaining_length(0)
            var_part += prop_len_bytes
        else:
            var_part += b"\x00"
    remaining_length = len(var_part)
    encoded_length = encode_remaining_length(remaining_length)
    packet = bytes([fixed_header_first_byte]) + encoded_length + var_part
    return packet
def send_puback_response(conn, packet_id, reason_code=0x00):
    print(f"\n[ENCODER] Sending PUBACK for PacketID={packet_id}")
    packet = build_mqtt5_puback(packet_id, reason_code)
    print(f"[ENCODER] PUBACK packet: {packet.hex()}")
    conn.sendall(packet)
