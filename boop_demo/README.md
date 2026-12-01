# Boop synthetic handoff lab

This route is part of SZL Command Lab. It is a synthetic, offline demonstration for reviewing a robot handoff record. The deterministic replay shows what a timestamped command journal supports. The trained advisory score appears beside it. Every review exposes the input and model hashes.

The three cases cover continuous evidence, a 500 ms capture gap and a complete late request where the advisory score disagrees with replay. Python performs the replay and model inference. Rust, Lean and coffee/materials cards identify adjacent demo lanes. They do not add field data to the handoff fixture.

Open `/boop` in the running Command Lab Space or use `/api/boop/case/{intact,gap,late}`. The public surface keeps the synthetic boundary explicit and does not claim field deployment, operator identity or incident causation.
