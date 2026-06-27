# Secure Device Onboarding: Conceptual Explanation

## 1. What is secure device onboarding?

Secure device onboarding is the process of introducing a new device into a managed network in a trusted and controlled way. Before a device can receive configuration or participate in network operations, it must prove its identity and establish trust with the management infrastructure. This typically involves identity provisioning, certificate distribution, secure bootstrapping of communication channels, and controlled authorization.

## 2. What is the role of the CA?

The Certificate Authority (CA) is the root of trust. It issues and signs certificates for both the management server and the devices. Every party trusts the CA certificate, so any certificate signed by the CA is automatically trusted. The CA's private key must be kept secret because anyone who controls it can issue trusted certificates.

## 3. What does the server certificate prove?

The server certificate proves the identity of the management server. When a device connects, it verifies the server's certificate against the trusted CA. This ensures the device is talking to the legitimate management server and not an impostor.

## 4. What does the client/device certificate prove?

The client certificate proves the identity of the industrial device. When the server receives a connection, it verifies the device's certificate against the trusted CA. This ensures only authorized devices can connect to the management server.

## 5. What does "certificate imprinting" mean in this prototype?

Certificate imprinting means provisioning the trusted CA certificate onto the device before deployment. In this prototype, the device loads `certs/ca.crt` as its trust anchor. In a real deployment, this would be stored in secure hardware such as a TPM or secure element during manufacturing or initial setup. Once imprinted, the device knows which servers to trust.

## 6. How does mutual TLS help establish trust?

Mutual TLS (mTLS) requires both the client and the server to present certificates and verify each other. The server proves its identity to the device, and the device proves its identity to the server. Both verifications happen during the TLS handshake, before any application data is exchanged. This establishes mutual authentication and an encrypted channel in one step.

## 7. How could this be extended?

### a. NETCONF/YANG
NETCONF is a network management protocol that uses YANG data models. The same mTLS channel could carry NETCONF-over-TLS sessions, allowing structured configuration exchanges.

#### Applying the prototype to NETCONF-over-TLS
NETCONF-over-TLS (RFC 7589) uses TLS with client certificate authentication — exactly the same trust model as this prototype. The mapping is straightforward:

| Prototype Component | NETCONF-over-TLS Equivalent |
|---------------------|----------------------------|
| `management_server.py` | NETCONF server (e.g., netopeer2-server, ConfD) |
| `industrial_device.py` | NETCONF client (e.g., ncclient, netopeer2-cli) |
| `certs/ca.crt` | Trusted CA certificate installed on both sides |
| `certs/server.crt` | Server TLS certificate presented by the NETCONF server |
| `certs/client.crt` | Client TLS certificate presented by the NETCONF client |
| JSON `hello` / `set_config` | NETCONF `<hello>` and `<edit-config>` RPCs |

Instead of exchanging custom JSON, the device and server would exchange NETCONF XML messages over the same mTLS tunnel. The server would still extract the client certificate's commonName to authorize operations, and the device would still verify the server's identity before sending any configuration data. The certificate provisioning and imprinting workflow remains identical.

### b. TSN configuration
The `set_config` operation could be extended to include Time-Sensitive Networking parameters such as stream reservations, gate control lists, and scheduling configurations.

### c. IEC/IEEE 60802 processes
IEC/IEEE 60802 defines secure TSN configuration for industrial automation. The onboarding flow could be aligned with its security requirements, including device identity attestation and authorized configuration workflows.

### d. Automated SecureTSN testbed configuration
The management server could be connected to a testbed orchestrator that automatically provisions certificates, pushes configurations, and verifies device behavior using standardized management interfaces.
