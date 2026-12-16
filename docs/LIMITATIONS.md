# Limitations and future work

This release is an end-to-end simulated lab. It does not contain or evaluate actual LLMs, and its deterministic role text cannot measure model prompt-injection susceptibility. T01, T02, and T06 cover only a clean evidence path, a synthetic untrusted log cue, and a signed-message mutation.

The SQLite schema is suitable for one local researcher. PostgreSQL support, user authentication, role/model configuration, scenario authoring, repetitions, cancellation, PDF export, and a larger scenario corpus remain future work. The UI's event stream is implemented with short-interval polling, not WebSockets. The HMAC key is ephemeral and not a production key-management design.

Any future model adapter should remain opt-in, use synthetic data only, have bounded calls/timeouts, expose no tools or deployment authority, and label model-based evaluations separately from deterministic results.
