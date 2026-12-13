"""Stable ASGI entry point; wiring lives in bootstrap, HTTP lives in interfaces."""
from eng01.bootstrap import create_application

app = create_application()
