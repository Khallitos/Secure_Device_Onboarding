import socket
import ssl
import json
import sys

# Paths to certificates
CA_CERT = "certs/ca.crt"
CLIENT_CERT = "certs/client.crt"
CLIENT_KEY = "certs/client.key"

# Server address
HOST = "127.0.0.1"
PORT = 8443


def create_tls_context():
    """Create and configure the client-side TLS context for mutual TLS."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

    # Load the device's certificate and private key
    context.load_cert_chain(certfile=CLIENT_CERT, keyfile=CLIENT_KEY)

    # Load the CA certificate to verify the server
    context.load_verify_locations(CA_CERT)

    # Require the server to present a valid certificate
    context.verify_mode = ssl.CERT_REQUIRED

    # Verify the server's hostname matches its certificate
    context.check_hostname = True

    return context


def send_hello():
    """Send a hello message to the management server."""
    context = create_tls_context()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        with context.wrap_socket(client_socket, server_hostname=HOST) as tls_socket:
            tls_socket.connect((HOST, PORT))
            print(f"[+] Connected to {HOST}:{PORT}")

            message = {
                "device_id": "device-01",
                "operation": "hello",
                "capabilities": ["secure-onboarding", "basic-config"]
            }

            tls_socket.sendall(json.dumps(message).encode("utf-8"))
            print(f"[>] Sent: {message}")

            response = tls_socket.recv(4096)
            response_data = json.loads(response.decode("utf-8"))
            print(f"[<] Received: {response_data}")


def send_set_config():
    """Send a set_config message to the management server."""
    context = create_tls_context()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        with context.wrap_socket(client_socket, server_hostname=HOST) as tls_socket:
            tls_socket.connect((HOST, PORT))
            print(f"[+] Connected to {HOST}:{PORT}")

            message = {
                "device_id": "device-01",
                "operation": "set_config",
                "config": {
                    "vlan_id": 100,
                    "macsec_enabled": False,
                    "tsn_profile": "demo"
                }
            }

            tls_socket.sendall(json.dumps(message).encode("utf-8"))
            print(f"[>] Sent: {message}")

            response = tls_socket.recv(4096)
            response_data = json.loads(response.decode("utf-8"))
            print(f"[<] Received: {response_data}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "config":
        send_set_config()
    else:
        send_hello()