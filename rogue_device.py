import socket
import ssl
import json

# Paths to certificates
CA_CERT = "certs/ca.crt"
ROGUE_CERT = "certs/untrusted/rogue.crt"
ROGUE_KEY = "certs/untrusted/rogue.key"

HOST = "127.0.0.1"
PORT = 8443


def create_tls_context():
    """Create TLS context using the untrusted rogue certificate."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_cert_chain(certfile=ROGUE_CERT, keyfile=ROGUE_KEY)
    context.load_verify_locations(CA_CERT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    return context


def main():
    """Attempt to connect with an untrusted certificate."""
    context = create_tls_context()

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            with context.wrap_socket(client_socket, server_hostname=HOST) as tls_socket:
                tls_socket.connect((HOST, PORT))
                print("[+] Connected (unexpected!)")

                message = {
                    "device_id": "rogue-device",
                    "operation": "hello"
                }
                tls_socket.sendall(json.dumps(message).encode("utf-8"))

                response = tls_socket.recv(4096)
                print(f"[<] Received: {response.decode('utf-8')}")

    except ssl.SSLError as e:
        print(f"[-] Connection rejected as expected: {e}")
    except Exception as e:
        print(f"[-] Connection failed as expected: {e}")


if __name__ == "__main__":
    main()