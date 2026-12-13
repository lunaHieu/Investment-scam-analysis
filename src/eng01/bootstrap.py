"""Composition root: the one place selecting runtime technical implementations."""
from eng01 import __version__
from eng01.application import AnalysisService, HealthService
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database
from eng01.interfaces.http import create_app


def create_application():
    settings = Settings()
    return create_app(
        health_service=HealthService(database_probe=lambda: check_database(settings), engine_version=__version__),
        analysis_service=AnalysisService(),
    )
