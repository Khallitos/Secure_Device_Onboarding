import socket
import ssl
import json

from schemas import validate, HELLO_SCHEMA, SET_CONFIG_SCHEMA

# Paths to certificates
CA_CERT = "certs/ca.crt"
SERVER_CERT = "certs/server.crt"
SERVER_KEY = "certs/server.key"

# Network settings
HOST = "127.0.0.1"
PORT = 8443


def create_tls_context():
    """Create and configure the server-side TLS context for mutual TLS."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    # Load the server's certificate and private key
    context.load_cert_chain(certfile=SERVER_CERT, keyfile=SERVER_KEY)

    # Load the CA certificate to verify client certificates
    context.load_verify_locations(CA_CERT)

    # Require clients to present a certificate signed by a trusted CA
    context.verify_mode = ssl.CERT_REQUIRED

    return context


def print_client_info(tls_socket):
    """Print identity information from the client's certificate."""
    cert = tls_socket.getpeercert()
    if not cert:
        print("  [WARN] No client certificate provided.")
        return

    subject = cert.get("subject")
    issuer = cert.get("issuer")

    print(f"  Client subject : {subject}")
    print(f"  Client issuer  : {issuer}")


def get_common_name(cert):
    """Extract the commonName from a certificate subject tuple."""
    subject = cert.get("subject", ())
    for entry in subject:
        for key, value in entry:
            if key == "commonName":
                return value
    return None


def handle_client(tls_socket):
    """Handle one client connection after TLS handshake."""
    try:
        data = tls_socket.recv(4096)
        if not data:
            print("  [WARN] Client sent no data.")
            return

        message = json.loads(data.decode("utf-8"))
        print(f"  Received: {message}")

        # Validate message structure against a simple JSON schema
        operation = message.get("operation")
        if operation == "hello":
            schema_error = validate(message, HELLO_SCHEMA)
        elif operation == "set_config":
            schema_error = validate(message, SET_CONFIG_SCHEMA)
        else:
            schema_error = f"Unknown operation: '{operation}'"

        if schema_error:
            print(f"  [SCHEMA] Validation failed: {schema_error}")
            response = {"status": "error", "message": f"Schema validation failed: {schema_error}"}
            tls_socket.sendall(json.dumps(response).encode("utf-8"))
            return

        cert = tls_socket.getpeercert()
        cn = get_common_name(cert)
        device_id = message.get("device_id")

        if device_id != cn:
            error_msg = f"Device ID mismatch: JSON says '{device_id}', certificate says '{cn}'"
            print(f"  [SECURITY] {error_msg}")
            response = {"status": "error", "message": error_msg}
            tls_socket.sendall(json.dumps(response).encode("utf-8"))
            return

        if operation == "hello":
            response = {
                "status": "ok",
                "message": "Hello from management server. mTLS handshake successful."
            }

        elif operation == "set_config":
            config = message.get("config")
            print(f"  [CONFIG] Device {device_id} requested config: {config}")
            response = {
                "status": "ok",
                "message": f"Configuration accepted for {device_id}."
            }

        else:
            response = {
                "status": "error",
                "message": f"Unknown operation: {operation}"
            }

        tls_socket.sendall(json.dumps(response).encode("utf-8"))

    except json.JSONDecodeError as e:
        print(f"  [ERROR] Invalid JSON received: {e}")
        response = {"status": "error", "message": "Invalid JSON"}
        tls_socket.sendall(json.dumps(response).encode("utf-8"))

    except Exception as e:
        print(f"  [ERROR] Failed to handle client: {e}")


def main():
    """Run the management server."""
    context = create_tls_context()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        print(f"Management server listening on {HOST}:{PORT}")
        print("Waiting for trusted industrial devices...\n")

        with context.wrap_socket(server_socket, server_side=True) as tls_server:
            while True:
                try:
                    tls_socket, address = tls_server.accept()
                    print(f"[+] Connection from {address}")

                    print_client_info(tls_socket)
                    handle_client(tls_socket)

                    tls_socket.close()
                    print(f"[-] Connection from {address} closed\n")

                except ssl.SSLError as e:
                    print(f"[-] Rejected untrusted connection from {address}: {e}\n")

                except Exception as e:
                    print(f"[-] Unexpected error handling connection: {e}\n")


if __name__ == "__main__":
    main()