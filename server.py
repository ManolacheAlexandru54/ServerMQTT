import socket
import threading
import transport
import decoder
import handler
import database

class MQTTServer:
    def __init__(self, host="127.0.0.1", port=1883, on_log=None, on_packet=None, on_connect=None, on_disconnect=None):
        self.host = host
        self.port = port
        self.on_log = on_log if on_log else self._default_log
        self.on_packet = on_packet if on_packet else self._default_packet_handler
        self.on_connect = on_connect if on_connect else (lambda addr: None)
        self.on_disconnect = on_disconnect if on_disconnect else (lambda addr: None)
        
        self.server_socket = None
        self.running = False
        

        self.handler = handler.MQTTHandler(on_log=self.on_log)

    def _default_log(self, msg):
        print(msg)

    def _default_packet_handler(self, packet_data):
        pass

    def handle_client(self, conn, addr):
        self.on_log(f"[MQTT SERVER] Client conectat: {addr}")
        self.on_connect(addr)
        i = 0
        last_will_flag = False
        try:
            while self.running:

                packet = transport.read_full_mqtt_packet(conn)
                if not packet:
                    self.on_log(f"[MQTT SERVER] Clientul {addr} a inchis conexiunea.")
                    break
                
                i += 1
                try:

                    decoded = decoder.decode_mqtt_packet(packet)
                    decoded['source_ip'] = addr[0]
                    decoded['source_port'] = addr[1]
                    decoded['raw_hex'] = packet.hex(" ", 1)
                    decoded['packet_length'] = len(packet)
                    
                    self.on_packet(decoded) 
                                        
                    ptype = decoded.get('packet_type_name', 'UNKNOWN')
                    self.on_log(f"[packet #{i}] Type: {ptype} from {addr}")
                    
                    if decoded.get('packet_type') == 1:
                        keep_alive = decoded.get('keep_alive', 0)
                        if keep_alive > 0:
                            timeout = keep_alive * 1.5
                            conn.settimeout(timeout)
                            self.on_log(f"[MQTT SERVER] Keep Alive enabled: {timeout}s timeout")

                    if decoded.get('packet_type') == 14:
                        last_will_flag = True
                        self.on_log(f"[MQTT SERVER] Client {addr} disconnected with last will message.")
                        break

                    database.save_packet(decoded)
    
                    responses = self.handler.handle_packet(decoded, conn)
                
                    for resp in responses:
                        action = resp.get('action')
                        if action == 'send':
                            transport.send_packet(resp['conn'], resp['data'])
                            
                except Exception as e:
                    self.on_log(f"[DECODE/HANDLE ERROR] {type(e).__name__}: {e}")
                    import traceback
                    traceback.print_exc()
        
        except ConnectionResetError:
            self.on_log(f"[MQTT SERVER] Conexiune intrerupta cu {addr}...")
        except socket.timeout:
            self.on_log(f"[MQTT SERVER] TIMEOUT Keep Alive expirat pentru {addr}")
        except Exception as e:
            self.on_log(f"[SERVER ERROR] {type(e).__name__}: {e}")
        finally:
            self.handler.cleanup_client(conn, last_will_flag=last_will_flag)
            conn.close()
            self.on_disconnect(addr)

    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            self.on_log(f"[MQTT SERVER] Server pornit pe {self.host}:{self.port}")
            self.on_log("[MQTT SERVER] Astept conexiuni...\n")
            while self.running:
                try:
                    conn, addr = self.server_socket.accept()
                    threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True).start()
                except OSError:
                    break
        except Exception as e:
            self.on_log(f"[START ERROR] {e}")

    def stop(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
