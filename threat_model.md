# Small Threat Model

## Assets

| Asset | Value | Location |
|-------|-------|----------|
| CA private key (`ca.key`) | Highest — controls trust | `certs/ca.key` |
| Server private key (`server.key`) | High — proves server identity | `certs/server.key` |
| Device private key (`client.key`) | High — proves device identity | `certs/client.key` |
| Device configuration | Medium — operational parameters | Sent over mTLS channel |
| Network availability | Medium — testbed must function | Server process and port 8443 |

## Threats and Mitigations

| Threat | Description | Mitigation in Prototype | Limitation |
|--------|-------------|------------------------|------------|
| **Rogue device connects** | An attacker device tries to join the testbed | Server requires a client certificate signed by the trusted CA (`CERT_REQUIRED`) | CA key must remain secret; no revocation checking |
| **Rogue server impersonates management** | An attacker sets up a fake management server | Client verifies server certificate against trusted CA and checks hostname (`check_hostname=True`) | Device must have the correct CA certificate imprinted |
| **CA private key compromise** | Attacker gains `ca.key` and issues trusted certs | File permissions set to `600`; prototype assumes secure storage | No HSM or offline CA in prototype |
| **Man-in-the-middle (MitM)** | Attacker intercepts traffic between device and server | TLS encrypts all traffic after mutual authentication | Endpoint compromise is out of scope |
| **Replay attack** | Attacker resends a captured valid message | TLS uses ephemeral session keys per connection | Application-level nonces not implemented |
| **Certificate spoofing** | Attacker forges a certificate | Cryptographic signature verification by CA | No OCSP/CRL revocation checking |
| **Device ID spoofing** | Trusted device sends a fake `device_id` in JSON | Server compares JSON `device_id` to certificate CN | Relies on certificate issuance discipline |
| **Denial of service** | Attacker floods server with connections | Handshake failures are logged and ignored | No rate limiting or connection throttling |

## Trust Assumptions

1. The CA private key is generated and stored securely.
2. Devices receive the correct CA certificate during imprinting.
3. Certificates are issued only to legitimate devices.
4. Private keys are not extracted from devices.
5. The server runs in a trusted environment.

## Out of Scope

- Certificate revocation (CRL / OCSP)
- Hardware security modules (HSM) or secure elements
- Network-level segmentation (VLANs, firewalls)
- Physical security of devices
- Advanced persistent threats or compromised endpoints
