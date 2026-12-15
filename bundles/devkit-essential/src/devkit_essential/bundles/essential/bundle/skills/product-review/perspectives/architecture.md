# Architecture and APIs

- Trace one request through contracts, owners, state changes and external dependencies to proof of the effect.
- Locate the enforcement point of each invariant.
- Compare composing at the boundary, consolidating ownership and splitting responsibilities.
- For similar payloads, check whether lifetimes or access rights differ.
- Identify the owner of each missing identifier, reverse lookup, consistent snapshot, transaction or permission.
- Account for contention, failure isolation, fan-out, repeated authorization, compatibility and migration.
  One public endpoint can multiply internal work.

Simulate one slow dependency and one request with insufficient authority.
Compare what the caller can safely infer, retry or recover under each option.
