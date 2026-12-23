# CS4: Cryptographic Key Management System (CKMS)

## System Description (input to T1)

The Cryptographic Key Management System (CKMS) enables secure key lifecycle
management for development teams in a multi-tenant cloud environment. Developers
request cryptographic keys and certificates for their applications, specifying
key type (symmetric, asymmetric), algorithm (AES-256, RSA-4096, ECDSA-P256),
intended use (data encryption, digital signing, authentication), and rotation
schedule. Each request includes a business justification and the application
identifier that will use the key.

Security administrators review key requests, approve or deny them based on
the organization's cryptographic policy, and assign keys to designated key
vaults partitioned by environment (development, staging, production). Once
approved, the system generates the key material using a hardware security module,
stores it in the vault with access controls, and issues credentials to the
requesting developer. Keys are never transmitted in plaintext; developers
receive vault access tokens scoped to their application and environment.

All keys have mandatory expiration dates determined by their algorithm and use
case. The system enforces a minimum 90-day advance notice before expiration
and queues automatic rotation for keys configured with rotation schedules.
Developers can request early rotation or revocation through the system.
Security administrators review revocation requests, approve high-risk
revocations immediately, and the system invalidates the key, updates the
revocation list, and notifies all applications currently accessing it.

Developers access active keys only through the vault API using their scoped
tokens; direct key export is prohibited for production keys. They can view
their application's assigned keys, expiration dates, usage logs, and pending
requests. Security administrators manage the cryptographic policy, configure
vault partitions, suspend developer access when a security incident is
detected, and approve emergency key operations. Auditors have read-only access
to all key operations, access logs, policy changes, and administrator actions
for compliance reporting.

The system authenticates developers through the organization's identity provider
and administrators through multi-factor hardware tokens. It maintains a
tamper-evident audit log recording every key generation, access, rotation,
revocation, policy change, and access-control modification with cryptographic
timestamps. At the end of each compliance period, the system archives key
metadata, generates usage and compliance reports (unexpired keys per vault,
rotation adherence rate, access-denial events), and exports audit logs for
external review. Key generation, rotation, and revocation operations are
atomic so that an application never receives a key in an intermediate or
inconsistent state.

## Why this domain

- **Complexity-matched structured workflow** — selected ex ante to match UCRAS
  on three actors, 17 requirements, eight domain concepts, nine system
  operations, and five behavioral invariants. Both use request/approval flows,
  expiration deadlines, access restrictions, exception approval, authentication,
  notification, auditing, and reporting.
- **Modern cryptographic domain** — represents contemporary cloud security needs
  (zero-trust, secrets management, compliance) without the dated feel of
  course registration or library circulation.
- **Independent replication context** — changes the domain from administration
  and lending to security operations while preserving the transaction-oriented
  workflow class. Divergence from UCRAS would identify a domain factor requiring
  analysis.
- **Contrasting role relative to SHEMS** — excludes continuous sensing, numerical
  optimization, forecasting, and physical-device control. Remains comparable to
  UCRAS rather than introducing another high-coupling case.
- This rationale is study metadata and is never passed to the agents.
