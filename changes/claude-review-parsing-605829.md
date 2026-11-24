kind: fixed
reason: direct request: findings B2, B5 and A9 of the pre-1.0 code review

The dead AI HTTP transport is gone from ai/providers.py (_HttpProvider, _shutdown_socket, _error_detail, _image_media_type, about 240 lines and their socket and proxy tests in tests/test_ai_providers.py): the Claude and Ollama plugins carry their own copies, and the module keeps ChatProvider, ChatReply, ProviderError, RouteUnavailable, Cancelled, parse_json_object, with a docstring that no longer claims to be the only HTTP code. The slide-call macros are one table in deck_editor (ALL_MACROS, PINNED_TO_PLAIN, PLAIN_TO_PINNED, DECK_CALL_RE); latex_edit, prose_spans, slide_usage.PINNED/PINNABLE and deck_language.PARTNER_MACROS read it, so a new macro cannot be missing from one of them. A compile listener that raises is logged with its traceback. deck_context.read_inputs reads <pdf>.inputs.json (UTF-8, None when missing or broken) for batch_render, preview_cli and preview_requests. Tests: tests/test_slide_call_macros.py, tests/test_deck_inputs.py.

NEW: Nothing changes for users.
- Behind the scenes, a failing compile hook now leaves a line in the log.
