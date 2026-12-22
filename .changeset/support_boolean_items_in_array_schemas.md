---
default: patch
---

# Support boolean `items` in array schemas

OpenAPI 3.1 allows `items` to be a boolean, most commonly `items: false` alongside `prefixItems` to describe a tuple. Previously, this caused the entire document to fail to parse. Now, `items: false` allows only the types in `prefixItems`, and `items: true` is treated the same as `items: {}`.

Fixes #1229.
