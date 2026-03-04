import threading
import encoder
import database

from datetime import datetime, timedelta
#Handler Module
class MQTTHandler:
    def __init__(self, on_log=None):
        self.lock = threading.RLock()
        self.on_log = on_log if on_log else self._default_log
        
        self.sessions = database.load_sessions() 
        self.retained_messages = database.load_retained() 
        
        self.active_connections = {} 
        self.conn_to_client = {}      
        self.wills = {}              
        self.will_timers = {}        
        self.packet_id_counter = 1
        
        self.topic_subscribers = {}
        self._rebuild_topic_subscribers()

    def _rebuild_topic_subscribers(self):
        self.topic_subscribers = {}
        for cid, session in self.sessions.items():
            subs = session.get('subs', {})
            for topic in subs:
                if topic not in self.topic_subscribers:
                    self.topic_subscribers[topic] = set()
                self.topic_subscribers[topic].add(cid)

    def _next_packet_id(self):
        pid = self.packet_id_counter
        self.packet_id_counter = (self.packet_id_counter % 65535) + 1
        return pid

    def _save_state(self):
        database.save_sessions(self.sessions)
        database.save_retained(self.retained_messages)

    def _default_log(self, msg):
        print(msg)

    def handle_packet(self, decoded, conn):
        responses = []
        packet_type = decoded.get('packet_type')

        if packet_type == 1: 
            responses.extend(self._handle_connect(decoded, conn))
        elif packet_type == 8: 
            responses.extend(self._handle_subscribe(decoded, conn))
        elif packet_type == 3: 
            responses.extend(self._handle_publish(decoded, conn))
        elif packet_type == 5: 
            responses.extend(self._handle_pubrec(decoded, conn))
        elif packet_type == 6: 
            responses.extend(self._handle_pubrel(decoded, conn))
        elif packet_type == 10: 
            responses.extend(self._handle_unsubscribe(decoded, conn))
        elif packet_type == 12: 
            responses.extend(self._handle_pingreq(decoded, conn))
        
        return responses

    def _handle_connect(self, decoded, conn):
        client_id = decoded.get('client_id', 'unknown')
        username = decoded.get('username')
        password = decoded.get('password_text')
        clean_start = decoded.get('clean_start', True)
        
        self.on_log(f"[HANDLER] Client requested connect: {client_id}, User: {username}, CleanStart: {clean_start}")

        if not database.check_credentials(username, password):
            self.on_log("[HANDLER] Authentication FAILED")
            packet = encoder.build_mqtt5_connack(session_present=False, reason_code=0x86)
            return [{'action': 'send', 'conn': conn, 'data': packet}]

        responses = []
        session_present = False
        
        with self.lock:
            if client_id in self.active_connections:
                old_conn = self.active_connections[client_id]
                if old_conn != conn:
                    self.on_log(f"[HANDLER] Closing old connection for {client_id}")

            self.active_connections[client_id] = conn
            self.conn_to_client[conn] = client_id

            current_time = datetime.now().isoformat()
            
            if clean_start:
                self.on_log(f"[HANDLER] DEBUG: Wiping session for {client_id} (CleanStart=True)")
                self.sessions[client_id] = {
                    'subs': {}, 
                    'queue': [], 
                    'created_at': current_time,
                    'last_active': current_time,
                }
                self._rebuild_topic_subscribers()
            else:
                self.on_log(f"[HANDLER] DEBUG: Attempting restore for {client_id} (CleanStart=False)")
                if client_id in self.sessions:
                    session_present = True
                    self.on_log(f"[HANDLER] Session restored for {client_id}")

                    self.sessions[client_id]['last_active'] = current_time
                    
                    queue = self.sessions[client_id].get('queue', [])
                    for qmsg in queue:
                        pid = self._next_packet_id() if qmsg['qos'] > 0 else None
                        packet = encoder.build_mqtt5_publish(qmsg['topic'], qmsg['payload'], qos=qmsg['qos'], packet_id=pid)
                        responses.append({'action': 'send', 'conn': conn, 'data': packet})
                    self.sessions[client_id]['queue'] = []
                else:
                    self.sessions[client_id] = {
                        'subs': {}, 
                        'queue': [],
                        'created_at': current_time,
                        'last_active': current_time
                    }

            if decoded.get('will_flag'):
                will_props = decoded.get('will_properties', {})
                will_delay = will_props.get('will_delay_interval', 0)
                
                self.wills[conn] = {
                    'topic': decoded.get('will_topic'),
                    'payload': decoded.get('will_payload', b''),
                    'qos': decoded.get('will_qos', 0),
                    'delay': will_delay
                }
            
            self._save_state()

        self.on_log("[HANDLER] Authentication SUCCESS")
        packet = encoder.build_mqtt5_connack(session_present=session_present, reason_code=0)
        responses.insert(0, {'action': 'send', 'conn': conn, 'data': packet})
        return responses

    def _handle_subscribe(self, decoded, conn):
        packet_id = decoded.get('packet_id')
        subscriptions = decoded.get('subscriptions', [])
        responses = []
        client_id = self.conn_to_client.get(conn)
        
        if packet_id is not None and subscriptions and client_id:
            reason_codes = []
            with self.lock:
                session = self.sessions[client_id]
                for sub in subscriptions:
                    topic_filter = sub['topic_filter']
                    qos = sub.get('qos', 0)
                    if qos > 2: qos = 2
                    
                    session['subs'][topic_filter] = qos
                    
                    if topic_filter not in self.topic_subscribers:
                        self.topic_subscribers[topic_filter] = set()
                    self.topic_subscribers[topic_filter].add(client_id)
                    
                    reason_codes.append(qos)
                    
                    if topic_filter in self.retained_messages:
                        rm = self.retained_messages[topic_filter]
                        pid = self._next_packet_id() if rm['qos'] > 0 else None
                        packet = encoder.build_mqtt5_publish(topic_filter, rm['payload'], qos=rm['qos'], packet_id=pid)
                        responses.append({'action': 'send', 'conn': conn, 'data': packet})
                
                self._save_state()
            
            packet = encoder.build_mqtt5_suback(packet_id, reason_codes)
            self.on_log(f"[HANDLER] Sent SUBACK for packet {packet_id}")
            responses.append({'action': 'send', 'conn': conn, 'data': packet})
            
        return responses

    def _handle_publish(self, decoded, conn):
        responses = []
        topic = decoded.get('topic')
        payload = decoded.get('payload_text', '')
        if payload == '':
             payload = decoded.get('payload', b'')
        qos = decoded.get('qos', 0)
        retain = decoded.get('retain', False)
        packet_id = decoded.get('packet_id')
        
        with self.lock:
            if retain:
                if payload:
                    self.retained_messages[topic] = {'payload': payload, 'qos': qos}
                else:
                    if topic in self.retained_messages:
                        del self.retained_messages[topic]
                self._save_state()

            target_cids = self.topic_subscribers.get(topic, set()).copy()
            
            for cid in target_cids:
                target_conn = self.active_connections.get(cid)
                sub_qos = self.sessions.get(cid, {}).get('subs', {}).get(topic, 0)
                effective_qos = min(qos, sub_qos)

                if target_conn:
                    if target_conn != conn:
                        try:

                            packet = encoder.build_mqtt5_publish(topic, payload, qos=effective_qos, packet_id=packet_id)
                            responses.append({'action': 'send', 'conn': target_conn, 'data': packet})
                        except Exception as e:
                            self.on_log(f"[HANDLER] Routing Error to {cid}: {e}")
                else:
                    self.on_log(f"[HANDLER] Queuing message for offline client {cid}")
                    self.sessions[cid]['queue'].append({
                        'topic': topic,
                        'payload': payload,
                        'qos': effective_qos
                    })
                    self._save_state()

        if qos == 1:
            if packet_id is not None:
                packet = encoder.build_mqtt5_puback(packet_id, reason_code=0x00)
                responses.append({'action': 'send', 'conn': conn, 'data': packet})
        elif qos == 2:
            if packet_id is not None:
                packet = encoder.build_mqtt5_pubrec(packet_id, reason_code=0x00)
                responses.append({'action': 'send', 'conn': conn, 'data': packet})
                
        return responses

    def _handle_pubrec(self, decoded, conn):
        responses = []
        packet_id = decoded.get('packet_id')
        if packet_id is not None:
            packet = encoder.build_mqtt5_pubrel(packet_id, reason_code=0x00)
            self.on_log(f"[HANDLER] Sent PUBREL for packet {packet_id}")
            responses.append({'action': 'send', 'conn': conn, 'data': packet})
        return responses

    def _handle_pubrel(self, decoded, conn):
        responses = []
        packet_id = decoded.get('packet_id')
        if packet_id is not None:
            packet = encoder.build_mqtt5_pubcomp(packet_id, reason_code=0x00)
            self.on_log(f"[HANDLER] Sent PUBCOMP for packet {packet_id}")
            responses.append({'action': 'send', 'conn': conn, 'data': packet})
        return responses

    def _handle_unsubscribe(self, decoded, conn):
        packet_id = decoded.get('packet_id')
        topic_filters = decoded.get('topic_filters', [])
        responses = []
        client_id = self.conn_to_client.get(conn)
        
        if packet_id is not None and client_id:
            with self.lock:
                session = self.sessions.get(client_id)
                if session:
                    for tf in topic_filters:
                        if tf in session['subs']:
                            del session['subs'][tf]
                        if tf in self.topic_subscribers and client_id in self.topic_subscribers[tf]:
                            self.topic_subscribers[tf].discard(client_id)
                            if not self.topic_subscribers[tf]:
                                del self.topic_subscribers[tf]
                self._save_state()
            
            reason_codes = [0x00] * len(topic_filters)
            packet = encoder.build_mqtt5_unsuback(packet_id, reason_codes)
            self.on_log(f"[HANDLER] Sent UNSUBACK for packet {packet_id}")
            responses.append({'action': 'send', 'conn': conn, 'data': packet})
            
        return responses

    def cleanup_client(self, conn, last_will_flag=False):
        with self.lock:
            client_id = self.conn_to_client.get(conn)
            
            if conn in self.will_timers:
                self.will_timers[conn].cancel()
                del self.will_timers[conn]
            
            if not last_will_flag and conn in self.wills:
                will = self.wills[conn]
                delay = will.get('delay', 0)
                topic = will['topic']
                
                subscribers = self.topic_subscribers.get(topic, set()).copy()
                target_conns = []
                for cid in subscribers:
                    target_conn = self.active_connections.get(cid)
                    if target_conn and target_conn != conn:
                        target_conns.append(target_conn)
                
                if delay > 0:
                    self.on_log(f"[HANDLER] Scheduling Last Will delivery in {delay} seconds to {len(target_conns)} subscribers")
                    timer = threading.Timer(delay, self._publish_will_delayed, args=(will, target_conns))
                    self.will_timers[conn] = timer
                    timer.start()
                else:
                    self._publish_will_delayed(will, target_conns)
            
            if last_will_flag:
                if conn in self.wills:
                    del self.wills[conn]

            if client_id:
                if self.active_connections.get(client_id) == conn:
                    del self.active_connections[client_id]
                if conn in self.conn_to_client:
                    del self.conn_to_client[conn]
            
            if conn in self.wills:
                del self.wills[conn]
    
    def _publish_will_delayed(self, will, target_connections):
        topic = will['topic']
        payload = will['payload']
        qos = will['qos']
        
        self.on_log(f"[HANDLER] Publishing Last Will to topic '{topic}' to {len(target_connections)} subscribers")
        
        for target_conn in target_connections:
            try:
                packet = encoder.build_mqtt5_publish(topic, payload, qos=0)
                target_conn.sendall(packet)
            except:
                pass

    def _handle_pingreq(self, decoded, conn):
        self.on_log("[HANDLER] Received PINGREQ, sending PINGRESP")
        packet = encoder.build_mqtt5_pingresp()
        return [{'action': 'send', 'conn': conn, 'data': packet}]

    def get_all_sessions(self):
        """Return a copy of all sessions."""
        self.check_expired_sessions()
        with self.lock:
            return dict(self.sessions)

    def delete_session(self, client_id):
        """Delete a specific session."""
        with self.lock:
            if client_id in self.sessions:
                del self.sessions[client_id]
                
                for topic, sset in list(self.topic_subscribers.items()):
                    if client_id in sset:
                        sset.discard(client_id)
                        if not sset:
                            del self.topic_subscribers[topic]
                
                self._save_state()
                return True
        return False

    def check_expired_sessions(self):
        limit = timedelta(seconds=300)
        now = datetime.now()
        with self.lock:
            expired_ids = []
            for cid, session in self.sessions.items():

                if cid in self.active_connections:

                    session['last_active'] = now.isoformat()
                    continue
                
                last_active_str = session.get('last_active')
                if not last_active_str:
                     session['last_active'] = now.isoformat()
                     continue
                
                try:
                    last_active = datetime.fromisoformat(last_active_str)
                    if now - last_active > limit:
                        expired_ids.append(cid)
                except ValueError:

                    session['last_active'] = now.isoformat()

            if expired_ids:
                self.on_log(f"[HANDLER] Cleaning up expired sessions: {expired_ids}")
                for cid in expired_ids:
                    if cid in self.sessions:
                        del self.sessions[cid]
                    
                    for topic, sset in list(self.topic_subscribers.items()):
                        if cid in sset:
                            sset.discard(cid)
                            if not sset:
                                del self.topic_subscribers[topic]
                
                self._save_state()