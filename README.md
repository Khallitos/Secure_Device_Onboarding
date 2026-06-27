# SecureTSN Secure Device Onboarding Prototype

This prototype demonstrates secure onboarding of a simplified industrial device using a local PKI and mutual TLS.

## Files

| File | Description |
|------|-------------|
| `gen-certs.sh` | Generates CA, server, client, and rogue certificates |
| `management_server.py` | TLS server that accepts only trusted devices and validates device identity |
| `industrial_device.py` | Trusted device client |
| `rogue_device.py` | Untrusted device client (demonstrates failure) |
| `schemas.py` | Lightweight JSON schema validation |
| `ncclient_attempt.py` | Attempted NETCONF-over-TLS connection with ncclient |
| `Makefile` | Convenience commands to run the demo |
| `explanation.md` | Conceptual explanation of secure onboarding |
| `threat_model.md` | Small threat model and trust assumptions |

## Requirements

- Linux or macOS
- Python 3
- OpenSSL
- Bash
- (Optional) `ncclient` for NETCONF attempt: `pip install -r requirements.txt`

## Setup

1. Generate certificates:

```bash
./gen-certs.sh
```

2. Start the management server in one terminal:

```bash
python3 management_server.py
```

3. Run the trusted device in another terminal:

```bash
python3 industrial_device.py
```

4. Run the trusted device with a config command:

```bash
python3 industrial_device.py config
```

5. Run the rogue device to demonstrate rejection:

```bash
python3 rogue_device.py
```

Or use the Makefile targets:

```bash
make run-server    # terminal 1
make run-client    # terminal 2
make run-rogue     # terminal 2
```

## Security Features

- **Mutual TLS:** Both server and client verify each other's certificates.
- **Certificate-to-device mapping:** The server extracts the certificate `commonName` and compares it with the `device_id` in the JSON payload. A mismatch is rejected.
- **JSON schema validation:** Incoming messages are validated against simple schemas before processing.
- **Untrusted client rejection:** Devices without a valid CA-signed certificate are rejected during the TLS handshake.

## Optional Bonus Features

- **Makefile:** One-command targets to run server, client, and rogue demos.
- **Threat model:** See `threat_model.md` for assets, threats, mitigations, and trust assumptions.
- **NETCONF-over-TLS note:** See `explanation.md` section 7a for how the same mTLS trust model maps to NETCONF.
- **ncclient attempt:** `ncclient_attempt.py` shows how the same client certificates would be used with `ncclient`. It requires `pip install ncclient` and a real NETCONF server (e.g., netopeer2-server) to succeed.

## Expected Output

### Successful connection

Server:
```
Management server listening on 127.0.0.1:8443
Waiting for trusted industrial devices...

[+] Connection from ('127.0.0.1', 54321)
  Client subject : ((('countryName', 'DE'),), (('organizationName', 'SecureTSN'),), (('commonName', 'device-01'),))
  Client issuer  : ((('countryName', 'DE'),), (('organizationName', 'SecureTSN'),), (('commonName', 'SecureTSN-Testbed-CA'),))
  Received: {'device_id': 'device-01', 'operation': 'hello', 'capabilities': ['secure-onboarding', 'basic-config']}
[-] Connection from ('127.0.0.1', 54321) closed
```

Client:
```
[+] Connected to 127.0.0.1:8443
[>] Sent: {'device_id': 'device-01', 'operation': 'hello', 'capabilities': ['secure-onboarding', 'basic-config']}
[<] Received: {'status': 'ok', 'message': 'Hello from management server. mTLS handshake successful.'}
```

### Failed connection (rogue device)

```
[-] Connection rejected as expected: [SSL: TLSV1_ALERT_UNKNOWN_CA] tlsv1 alert unknown ca (_ssl.c:1129)
```

### Failed connection (device ID mismatch)

If a trusted device sends a JSON `device_id` that does not match its certificate `commonName`, the server rejects it at the application layer:

```
[+] Connection from ('127.0.0.1', 54322)
  Client subject : ((('countryName', 'DE'),), (('organizationName', 'SecureTSN'),), (('commonName', 'device-01'),))
  Client issuer  : ((('countryName', 'DE'),), (('organizationName', 'SecureTSN'),), (('commonName', 'SecureTSN-Testbed-CA'),))
  Received: {'device_id': 'device-99', 'operation': 'hello', 'capabilities': ['secure-onboarding', 'basic-config']}
  [SECURITY] Device ID mismatch: JSON says 'device-99', certificate says 'device-01'
[-] Connection from ('127.0.0.1', 54322) closed
```

## Sources and Tools

- Python 3 `ssl` module documentation
- OpenSSL documentation
- AI assistant (Kimi k2.7) used for guidance and code structure
