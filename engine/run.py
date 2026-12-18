import os

from app import create_app
from app.extensions import socketio
from app.workers.mail_worker import start_mail_worker

app = create_app()

if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG") == "1"

    # U debug modu Werkzeug pokrece dva procesa (reloader i server). Mejl worker se
    # pokrece samo u onom koji stvarno servira aplikaciju, da ne bi nastala dva workera.
    if not debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        start_mail_worker()

    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=debug,
        allow_unsafe_werkzeug=True,
    )