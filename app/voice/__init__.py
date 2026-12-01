"""Sarvam voice calls (POST /v1/chat/completions): the call orchestration ported from voice-oan-api.

Shared with chat: tools, skills tree (each skill's voice/ text), session state, model registry and router.
Mounted only when VOICE_ROUTE_ENABLED=true (main.py)."""
