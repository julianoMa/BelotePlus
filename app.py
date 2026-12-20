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

import sys
sys.dont_write_bytecode = True

# Logging first, so that everything (even import errors) ends up in the log file
from config.logger import get_logger
from config.settings import VERSION
_log = get_logger("beloteplus")
_log.info("=" * 60)
_log.info(f"🚀 BelotePlus {VERSION} starting")

import logging
import os

import pytest

from flask import Flask, request, redirect, url_for, make_response, got_request_exception

import common
import core
import interfaces

app = Flask(__name__, template_folder=common.ressource_path("templates"))
app.secret_key = os.urandom(24)
app.debug = True

# Register routes
interfaces.register_bps(app)

# Load multi-languages support
core.load_translations()

@app.after_request
def log_request(response):
    """Log every page call (not static files) to help debugging"""
    if not request.path.startswith("/static"):
        _log.debug(f"{request.method} {request.full_path.rstrip('?')} -> {response.status_code}")
    return response

def log_exception(sender, exception, **extra):
    """Log errors raised while serving a page, with the full traceback"""
    _log.error(f"Erreur sur {request.method} {request.full_path.rstrip('?')} (formulaire : {dict(request.form)})", exc_info=exception)

got_request_exception.connect(log_exception, app)

@app.context_processor
def inject_language():
    """inject lang in all templates"""
    lang = request.cookies.get('language', 'fr')
    return {
        'current_lang': lang,
        't': core.get_all_translations(lang)
    }

@app.route("/set-language/<lang>")
def set_language(lang):
    """change user lang"""
    if lang not in ['fr', 'en']:
        lang = 'fr'
    _log.debug(f"Langue changée : {lang}")
    
    resp = make_response(redirect(request.referrer or url_for('index.index')))
    resp.set_cookie('language', lang, max_age=31536000)
    return resp


# Starting server
if __name__ == "__main__":
    _log.info("🛠️  Starting checks...")
    
    logging.disable(logging.CRITICAL)  # keep the tests' fake tournaments out of the log file
    tests_result = pytest.main(["-q"])
    logging.disable(logging.NOTSET)
    if tests_result == 0:
        _log.info("✅ Tests")
    else:
        _log.warning(f"⚠️  Tests: some tests failed or could not run (pytest exit code {int(tests_result)})")

    if common.db_checks() == True:
        _log.info("✅ Database ")
        
    common.start_server(app)