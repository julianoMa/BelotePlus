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
import platform


def get_appdata_dir():
    """Retourne le dossier de données de BelotePlus (BDD, logs...), le crée si besoin"""
    if platform.system() == "Windows":
        appdata_dir = os.path.join(os.environ['APPDATA'], 'BelotePlus')
    else:
        appdata_dir = os.path.join(os.environ.get('XDG_DATA_HOME', os.path.expanduser('~/.local/share')), 'BelotePlus')

    os.makedirs(appdata_dir, exist_ok=True)

    return appdata_dir
