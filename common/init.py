# BelotePlus - Gestionnaire de concours de belote
# Copyright (C) 2025  Juliano Martins - Un Ange pour Juliano
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import os

import data
from config.logger import get_logger, LOG_PATH

_log = get_logger("beloteplus")

def start_server(app):
    """Démarre le serveur"""
    _log.info("⏳ Starting web server...")

    _log.info("✅ Web server started")
    _log.info("💻 App is launched on http://127.0.0.1:8080/")

    import webbrowser
    webbrowser.open("http://127.0.0.1:8080")

    from waitress import serve
    try:
        serve(app, host="0.0.0.0", port=8080, threads=4)
    except Exception:
        _log.critical("Le serveur web s'est arrêté sur une erreur", exc_info=True)
        raise
    _log.info("Serveur web arrêté")


def db_checks():
    """Crée la base de donnée si elle n'existe pas et l'initialise avec les tables"""
    _log.info(f"📁 Database: {data.DB_PATH}")
    _log.info(f"📝 Log file: {LOG_PATH}")

    if not os.path.exists(data.DB_PATH):
        os.makedirs(os.path.dirname(data.DB_PATH), exist_ok=True)
        open(data.DB_PATH, "x")
        _log.info("⏳ Creating Database...")

    if len(data.get_tables()) == 0:
        _log.info("⏳ Initializing Database...")
        data.init_db()

    return True