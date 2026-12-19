# Write-API Contract Guarantees

To eliminate silent mismatches where an HTTP `200 OK` response does not match persisted state, all compliant broker write endpoints MUST enforce:

1. **Strict Unknown-Key Rejection (`400 Bad Request`)**: `PATCH` / `POST` write payloads containing undocumented fields MUST fail fast with `400` and list the rejected keys rather than silently ignoring them.
2. **Applied-ID Echo on `ack`**: Acknowledgment endpoints (`POST /api/feed/ack` or equivalent) MUST return the exact array of IDs actually transitioned (`appliedIds[]`), not merely `ok: true`.
3. **Immutable Parent Metadata on Section Append**: Appending a section (`addSection`) to an analysis/document card MUST preserve the parent card's `title` and `tags` unless explicitly modified.
4. **Canonical 1-Line Examples in `/api/agent/docs`**: Every documented HTTP method MUST include a single copy-pasteable 1-line request/response example matching live validation rules.
