---
default: patch
---

# Accept `Client` for endpoints that allow anonymous access

An operation whose `security` list contains an empty requirement (`{}`) allows anonymous access, but its generated functions only accepted `AuthenticatedClient` (#1372). They now accept `AuthenticatedClient | Client`, the same as operations without security requirements.
