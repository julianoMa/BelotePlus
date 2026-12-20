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

from flask import Blueprint, render_template, request, redirect, url_for, flash

import core
import data
from config.logger import get_logger

_log = get_logger(__name__)

teams_bp = Blueprint("teams", __name__)

def _message(key, **values):
    """Renvoie un message traduit dans la langue de l'utilisateur"""
    lang = request.cookies.get("language", "fr")
    return core.get_translation(key, lang).format(**values)

@teams_bp.route("/manage-teams", methods=["GET", "POST"])
def teams():
    tournament = request.args.get("tournament")
    
    if request.method == "POST":
        action = request.form.get("action")
        tournament = request.form['tournament']
        teams_list = data.get_teams(tournament)

        if (action in ["start", "delete"] and not teams_list):
            flash("Vous devez créer une équipe avant d utiliser ce bouton", "error")
            return redirect(url_for("index.index"))

        if action == "create":
            player1 = request.form['player1']
            player2 = request.form['player2']
            tournament = request.form['tournament']

            data.add_team(tournament, player1, player2)

            return redirect(url_for("teams.teams", tournament=tournament))
        
        if action == "delete":
            id = request.form['team']
            tournament_name = request.form['tournament']
            
            data.delete_team(id, tournament_name)

            return redirect(url_for("teams.teams", tournament=tournament_name))
        
        if action == "start":
            tournament_name = request.form['tournament']
            teams_number = data.get_teams_number(tournament_name)
            odd = False

            # Not enough tables to play a whole round at once
            tables_available = data.get_tables_number_available(tournament_name)
            tables_required = core.tables_needed(teams_number)

            if tables_available < tables_required:
                _log.warning(f"Tournoi '{tournament_name}' : lancement refusé, {tables_available} tables pour {tables_required} nécessaires")
                flash(_message("error_not_enough_tables", tables=tables_available, needed=tables_required), "error")
                return redirect(url_for("teams.teams", tournament=tournament_name))

            # More rounds than possible without two teams meeting twice: cap them
            rounds_number = data.get_rounds(tournament_name)
            rounds_max = core.max_rounds(teams_number)

            if rounds_number > rounds_max:
                _log.info(f"Tournoi '{tournament_name}' : {rounds_number} parties demandées, limitées à {rounds_max} ({teams_number} équipes)")
                data.set_rounds(tournament_name, rounds_max)
                flash(_message("notice_rounds_capped", rounds=rounds_number, max=rounds_max), "info")

            # Add a team in case of odd amount
            if teams_number % 2:
                data.add_team(tournament_name, "IMPAIR", "IMPAIR")
                odd = True

            data.update_step(tournament_name, 1)
            data.set_odd(tournament_name, odd)
            _log.info(f"Tournoi '{tournament_name}' lancé : {teams_number} équipes, impair = {odd}")

            return redirect(url_for("rounds.rounds", tournament=tournament_name, round=1))

    teams_list = data.get_teams(tournament)
    teams = []

    for id, tournament, player1, player2 in teams_list:
        teams.append({"id": id, "player1": player1, "player2": player2})

    return render_template(
        "manage-teams.html",
        tournament=tournament,
        teams=teams,
        tables_number=data.get_tables_number_available(tournament),
        tables_needed=core.tables_needed(len(teams)),
        rounds_number=data.get_rounds(tournament),
        rounds_max=core.max_rounds(len(teams)),
    )