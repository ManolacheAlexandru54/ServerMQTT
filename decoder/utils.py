def get_packet_type_name(packet_type):
    types = {
        1: 'CONNECT', 2: 'CONNACK', 3: 'PUBLISH', 4: 'PUBACK', 5: 'PUBREC',
        6: 'PUBREL', 7: 'PUBCOMP', 8: 'SUBSCRIBE', 9: 'SUBACK', 10: 'UNSUBSCRIBE',
        11: 'UNSUBACK', 12: 'PINGREQ', 13: 'PINGRESP', 14: 'DISCONNECT', 15: 'AUTH'
    }
    return types.get(packet_type, 'UNKNOWN')
def get_connack_reason_code_name(code):
    codes = {
        0x00: "Success",
        0x80: "Unspecified error",
        0x81: "Malformed Packet",
        0x82: "Protocol Error",
        0x83: "Implementation specific error",
        0x84: "Unsupported Protocol Version",
        0x85: "Client Identifier not valid",
        0x86: "Bad User Name or Password",
        0x87: "Not authorized",
        0x88: "Server unavailable",
        0x89: "Server busy",
        0x8A: "Banned",
        0x8C: "Bad authentication method",
        0x8D: "Keep Alive timeout",
        0x8E: "Session taken over",
        0x8F: "Topic Filter invalid",
        0x90: "Topic Name invalid",
        0x95: "Packet too large",
        0x97: "Quota exceeded",
        0x99: "Payload format invalid",
        0x9A: "Retain not supported",
        0x9B: "QoS not supported",
        0x9C: "Use another server",
        0x9D: "Server moved",
        0x9E: "Shared Subscriptions not supported",
        0x9F: "Connection rate exceeded",
        0xA0: "Maximum connect time",
        0xA1: "Subscription Identifiers not supported",
        0xA2: "Wildcard Subscriptions not supported"
    }
    return codes.get(code, f"Unknown ({hex(code)})")
def get_puback_reason_code_name(code):
    if code == 0x00: return "Success"
    if code == 0x10: return "No matching subscribers"
    if code >= 0x80: return "Error"
    return f"Unknown ({hex(code)})"
def get_pubrec_reason_code_name(code):
    if code == 0x00: return "Success"
    if code >= 0x80: return "Error"
    return f"Unknown ({hex(code)})"
def get_pubrel_reason_code_name(code):
    if code == 0x00: return "Success"
    if code == 0x92: return "Packet Identifier not found"
    if code >= 0x80: return "Error"
    return f"Unknown ({hex(code)})"
def get_pubcomp_reason_code_name(code):
    if code == 0x00: return "Success"
    if code >= 0x80: return "Error"
    return f"Unknown ({hex(code)})"
def get_suback_reason_code_name(code):
    codes = {
        0x00: "Granted QoS 0",
        0x01: "Granted QoS 1",
        0x02: "Granted QoS 2",
        0x80: "Unspecified error",
        0x83: "Implementation specific error",
        0x87: "Not authorized",
        0x8F: "Topic Filter invalid",
        0x91: "Packet Identifier in use",
        0x97: "Quota exceeded",
        0x9E: "Shared Subscriptions not supported",
        0xA1: "Subscription Identifiers not supported",
        0xA2: "Wildcard Subscriptions not supported"
    }
    return codes.get(code, f"Unknown ({hex(code)})")
def get_unsuback_reason_code_name(code):
    codes = {
        0x00: "Success",
        0x11: "No subscription existed",
        0x80: "Unspecified error",
        0x83: "Implementation specific error",
        0x87: "Not authorized",
        0x8F: "Topic Filter invalid",
        0x91: "Packet Identifier in use"
    }
    return codes.get(code, f"Unknown ({hex(code)})")
def get_disconnect_reason_code_name(code):
    codes = {
        0x00: "Normal disconnection",
        0x04: "Disconnect with Will Message",
        0x80: "Unspecified error",
        0x81: "Malformed Packet",
        0x82: "Protocol Error",
        0x83: "Implementation specific error",
        0x87: "Not authorized",
        0x89: "Server busy",
        0x8B: "Server shutting down",
        0x8D: "Keep Alive timeout",
        0x8E: "Session taken over",
        0x8F: "Topic Filter invalid",
        0x90: "Topic Name invalid",
        0x93: "Receive Maximum exceeded",
        0x94: "Topic Alias invalid",
        0x95: "Packet too large",
        0x96: "Message rate too high",
        0x97: "Quota exceeded",
        0x98: "Administrative action",
        0x99: "Payload format invalid",
        0x9A: "Retain not supported",
        0x9B: "QoS not supported",
        0x9C: "Use another server",
        0x9D: "Server moved",
        0x9E: "Shared Subscriptions not supported",
        0x9F: "Connection rate exceeded",
        0xA0: "Maximum connect time",
        0xA1: "Subscription Identifiers not supported",
        0xA2: "Wildcard Subscriptions not supported"
    }
    return codes.get(code, f"Unknown ({hex(code)})")
def get_auth_reason_code_name(code):
    codes = {
        0x00: "Success",
        0x18: "Continue authentication",
        0x19: "Re-authenticate"
    }
    return codes.get(code, f"Unknown ({hex(code)})")
