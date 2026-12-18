# Security and Privacy

This repository is a local portfolio demo only. It has no authentication, authorization, tenant isolation, transport configuration, or production security hardening. Do not deploy it publicly with real data and do not enter PHI.

- All names and observations are synthetic.
- Never commit `.env`, API keys, passwords, database files, or personal information.
- `.env.example` is safe and contains placeholders only.
- Before production: implement identity, least-privilege RBAC, facility-scoped authorization, TLS, encryption at rest, secrets management, secure logging, retention/deletion controls, backups, vulnerability management, incident response, and a formal privacy/security assessment.
- Any healthcare deployment would require applicable legal, regulatory, contractual, clinical-safety, and vendor reviews. This project does not claim HIPAA compliance.
