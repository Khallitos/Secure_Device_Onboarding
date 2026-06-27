"""Attempted NETCONF-over-TLS connection using ncclient.

This script demonstrates how the same certificate-based mutual TLS trust model
would be used with ncclient to connect to a NETCONF server. It will fail against
the custom management_server.py in this prototype because that server does not
speak NETCONF. To make this work, a NETCONF server such as netopeer2-server would
need to be running on port 830 (or another configured port).
"""

try:
    from ncclient import manager
except ImportError:
    print("[-] ncclient is not installed.")
    print("    Install it with: pip install ncclient")
    print("    Skipping NETCONF attempt.")
    raise SystemExit(0)

HOST = "127.0.0.1"
PORT = 8443
CA_CERT = "certs/ca.crt"
CLIENT_CERT = "certs/client.crt"
CLIENT_KEY = "certs/client.key"


def main():
    print("[*] Attempting NETCONF-over-TLS connection with ncclient...")
    print(f"    Host: {HOST}:{PORT}")
    print(f"    CA:   {CA_CERT}")
    print(f"    Cert: {CLIENT_CERT}")
    print()
    print("[!] Note: This prototype's management_server.py is not a NETCONF server.")
    print("    This script is expected to fail here, but shows how the same mTLS")
    print("    certificates would be used with ncclient against netopeer2-server.")
    print()

    try:
        with manager.connect(
            host=HOST,
            port=PORT,
            username="device-01",
            key_filename=None,
            hostkey_verify=False,
            device_params={"name": "default"},
            allow_agent=False,
            look_for_keys=False,
            # ncclient uses Paramiko by default for SSH; TLS support depends on
            # transport. For NETCONF-over-TLS, ncclient can use the 'tls'
            # transport if configured. The following is illustrative.
            # manager.connect does not expose TLS options directly in all
            # versions, so this call is expected to fail or require SSH.
        ) as m:
            print("[+] Connected to NETCONF server (unexpected in this prototype)")
            print(f"    Server capabilities: {m.server_capabilities}")

    except Exception as e:
        print(f"[-] NETCONF connection failed as expected: {e}")
        print()
        print("To run this successfully:")
        print("  1. Install netopeer2-server or another NETCONF-over-TLS server.")
        print("  2. Configure it with certs/server.crt and certs/server.key.")
        print("  3. Trust certs/ca.crt on the server side.")
        print("  4. Run this script against the NETCONF server port (usually 830).")


if __name__ == "__main__":
    main()
