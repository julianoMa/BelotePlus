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

# Logs de l'application : tout est écrit, ligne par ligne et horodaté, dans
# %AppData%/BelotePlus/beloteplus.log (le même dossier que la BDD, voir config/paths.py).
# Les messages sont aussi affichés dans la console quand il y en a une.
#
# Utilisation dans un module :
#     from config.logger import get_logger
#     _log = get_logger(__name__)
#     _log.info("Tournoi créé")

import logging
import os
import sys
import threading
from logging.handlers import RotatingFileHandler

from config.paths import get_appdata_dir

LOG_PATH = os.path.join(get_appdata_dir(), 'beloteplus.log')
LOG_MAX_BYTES = 2 * 1024 * 1024  # 2 Mo par fichier
LOG_BACKUP_COUNT = 5             # beloteplus.log.1 ... .5 gardés en archive

_configured = False


def setup_logging():
    """Configure le logger racine (fichier + console). Peut être appelé plusieurs fois."""
    global _configured
    if _configured:
        return
    _configured = True

    # Launched by pytest on its own (not by app.py): do not write tests into the user's log file
    if 'pytest' in sys.modules:
        return

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    file_handler = RotatingFileHandler(LOG_PATH, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUP_COUNT, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'))
    root.addHandler(file_handler)

    # Console only if there is one (no stdout when the .exe is built without console)
    if sys.stdout is not None:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter('%(message)s'))
        root.addHandler(console_handler)

    # Third-party libraries: keep only what matters
    logging.getLogger('waitress.queue').setLevel(logging.CRITICAL)  # queue warnings flood the logs
    logging.getLogger('sqlalchemy').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    # Page errors are already logged by app.py (with the form data), skip waitress' duplicate
    logging.getLogger('waitress').addFilter(lambda record: not str(record.msg).startswith('Exception while serving'))

    # Crashes that nobody catches also go to the log file
    def log_uncaught(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            logging.getLogger('beloteplus').info("Arrêt demandé (Ctrl+C)")
            return
        logging.getLogger('beloteplus').critical("Erreur non gérée", exc_info=(exc_type, exc_value, exc_tb))

    def log_uncaught_thread(args):
        if args.exc_type is SystemExit:
            return
        logging.getLogger('beloteplus').critical(
            f"Erreur non gérée dans le thread {args.thread.name if args.thread else '?'}",
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.excepthook = log_uncaught
    threading.excepthook = log_uncaught_thread


def get_logger(name='beloteplus'):
    """Retourne un logger configuré"""
    setup_logging()
    return logging.getLogger(name)
