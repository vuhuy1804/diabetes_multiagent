"""Flask entrypoint, Phase 2. Run from project root: python backend/app.py."""
from __future__ import annotations

import os
import socket
import sys
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / '.env', override=False)

from api.routes import api_bp  # noqa: E402  .env must be loaded before initializing services


def ensure_backend_port_available(host: str, port: int) -> None:
    """Reject an existing listener, including Windows SO_REUSEADDR listeners.

    This startup check prevents sequential launches from serving different
    configuration snapshots on one address. It is not an interprocess lock.
    """
    family = socket.AF_INET6 if ':' in host else socket.AF_INET
    try:
        with socket.socket(family, socket.SOCK_STREAM) as probe:
            if os.name == 'nt':
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            probe.bind((host, port))
    except OSError:
        raise RuntimeError('Backend address is already in use or unavailable. Stop the existing backend before restarting.') from None


def create_app(*, chat_store=None, chat_llm=None, chat_coordinator=None, chat_clock=None, chat_repository=None) -> Flask:
    app = Flask(__name__)
    # JSON is serialized as ASCII escape sequences for Windows PowerShell 5.1 compatibility.
    # JSON clients still decode the escapes back to original Vietnamese Unicode text.
    app.json.ensure_ascii = True
    app.register_blueprint(api_bp)
    from api.chat_routes import create_chat_blueprint
    from api.routes import _coordinator
    options = {'store': chat_store, 'llm': chat_llm, 'coordinator': chat_coordinator, 'repository': chat_repository}
    if chat_clock is not None:
        options['clock'] = chat_clock
    chat_bp, runtime = create_chat_blueprint(_coordinator, **options)
    app.register_blueprint(chat_bp)
    app.extensions['chat_runtime'] = runtime
    return app


if __name__ == '__main__':
    host, port = os.getenv('FLASK_HOST', '127.0.0.1'), int(os.getenv('FLASK_PORT', '5000'))
    try:
        ensure_backend_port_available(host, port)
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2)
    app = create_app()
    app.run(host=host, port=port, debug=False)
