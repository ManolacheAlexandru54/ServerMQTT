def read_full_mqtt_packet(conn):
        try:
            fixed_header = conn.recv(1)
        except Exception:
            return None
        if not fixed_header or len(fixed_header) < 1:
            return None
        multiplier = 1
        remaining_length = 0
        encoded_bytes = b""
        while True:
            try:
                byte = conn.recv(1)
            except Exception:
                return None
            if not byte:
                return None
            encoded_bytes += byte
            encoded_byte = byte[0]
            remaining_length += (encoded_byte & 127) * multiplier
            multiplier *= 128
            if (encoded_byte & 128) == 0:
                break
            if multiplier > 128 * 128 * 128:
                return None  
        if remaining_length > 0:
            rest = b""
            while len(rest) < remaining_length:
                try:
                    chunk = conn.recv(min(4096, remaining_length - len(rest)))
                except Exception:
                    return None
                if not chunk:
                    return None
                rest += chunk
        else:
            rest = b""
        full_packet = fixed_header + encoded_bytes + rest
        return full_packet

def send_packet(conn, packet):
    try:
        conn.sendall(packet)
    except Exception as e:
        print(f"[TRANSPORT] Send failed: {e}")
        raise e
