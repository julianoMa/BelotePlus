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
from sqlalchemy import create_engine, inspect, func
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager
from .models import Base, Tournament, Team, Ranking, TeamPoints, Repartition
from config.paths import get_appdata_dir
from config.logger import get_logger

_log = get_logger(__name__)


def get_db_path():
    """Retourne le chemin d'accès à la BDD dans les fichiers système"""
    return os.path.join(get_appdata_dir(), 'belote.db')

# config db
DB_PATH = get_db_path()
DATABASE_URL = f'sqlite:///{DB_PATH}'

# engine et session
engine = create_engine(DATABASE_URL, echo=False)
session_factory = sessionmaker(bind=engine)
Session = scoped_session(session_factory)


@contextmanager
def get_session():
    """Context manager pour gérer automatiquement les sessions"""
    session = Session()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        _log.error(f"Erreur pendant une opération BDD, transaction annulée : {e!r}")
        raise e
    finally:
        session.close()


def init_db():
    """Initialise la base de données en créant toutes les tables"""
    Base.metadata.create_all(engine)
    _log.info(f"Tables créées : {', '.join(Base.metadata.tables.keys())}")


def get_tables():
    """Retourne la liste des tables dans la base de données"""
    inspector = inspect(engine)
    return [(table,) for table in inspector.get_table_names()]


# ======================
# TOURNAMENTS
# ======================

def get_tournaments_names():
    """Récupère tous les noms de tournois"""
    with get_session() as session:
        tournaments = session.query(Tournament.name).order_by(Tournament.id).all()
        return [t.name for t in tournaments]


def create_tournament(name, rounds_number, tables_number):
    """Crée un nouveau tournoi"""
    with get_session() as session:
        tournament = Tournament(
            name=name,
            rounds_number=rounds_number,
            tables_number=tables_number,
            step=0
        )
        session.add(tournament)
    _log.info(f"Tournoi créé : '{name}' ({rounds_number} parties, {tables_number} tables)")


def get_tournament_id(tournament_name):
    """Récupère l'ID d'un tournoi par son nom"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        return tournament.id if tournament else None


def get_tournament_by_name(tournament_name):
    """Récupère un tournoi par son nom"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            # detach object from session before returning, so it can be used outside
            session.expunge(tournament)
        return tournament


def delete_tournament(tournament_name):
    """Supprime un tournoi par son nom"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            session.delete(tournament)
            _log.info(f"Tournoi supprimé : '{tournament_name}'")
        else:
            _log.warning(f"Suppression impossible, tournoi introuvable : '{tournament_name}'")


def get_step(tournament_name):
    """Récupère l'étape actuelle d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        return tournament.step if tournament else 0


def update_step(tournament_name, step):
    """Met à jour l'étape d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            tournament.step = step
            _log.info(f"Tournoi '{tournament_name}' : passage à l'étape {step}")
        else:
            _log.warning(f"Mise à jour d'étape impossible, tournoi introuvable : '{tournament_name}'")


def get_rounds(tournament_name):
    """Récupère le nombre de rounds d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        return tournament.rounds_number if tournament else 0

def set_rounds(tournament_name, rounds_number):
    """Change le nombre de rounds d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            tournament.rounds_number = rounds_number
            _log.info(f"Tournoi '{tournament_name}' : nombre de parties changé à {rounds_number}")


def get_tables_number_available(tournament_name):
    """Récupère le nombre de tables disponibles d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        return tournament.tables_number if tournament else 0


def get_odd(tournament_name):
    """Récupère si le tournois a un nombre pair ou impair d'équipes"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        return tournament.odd 
    
def set_odd(tournament_name, odd): 
    """Change le nombre d'équipe en pair ou impair"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            tournament.odd = odd
            _log.debug(f"Tournoi '{tournament_name}' : nombre d'équipes impair = {odd}")

# ======================
# TEAMS
# ======================

def get_teams(tournament_name):
    """Récupère toutes les équipes d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if not tournament:
            return []
        
        teams = session.query(Team).filter_by(tournament_id=tournament.id).all()
        # convert to tuples for compatibility with previous implementation
        return [(t.team_id, tournament_name, t.player1, t.player2) for t in teams]
    
def get_teams_number(tournament_name):
    """Retourne le nombre total d'équipe"""
    with get_session() as session:
        return session.query(func.count(Team.team_id)).join(Tournament).filter(Tournament.name == tournament_name).scalar() or 0

def add_team(tournament_name, player1, player2):
    """Ajoute une équipe à un tournoi (team_id unique par tournoi)"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if not tournament:
            _log.warning(f"Ajout d'équipe impossible, tournoi introuvable : '{tournament_name}'")
            return None

        last_team = (
            session.query(Team.team_id)
            .filter(Team.tournament_id == tournament.id)
            .order_by(Team.team_id.desc())
            .first())

        next_team_id = 1 if last_team is None else last_team[0] + 1

        team = Team(
            tournament_id=tournament.id,
            team_id=next_team_id,
            player1=player1,
            player2=player2
        )

        session.add(team)
        session.commit()
        _log.info(f"Tournoi '{tournament_name}' : équipe {next_team_id} ajoutée ({player1} / {player2})")
        return team


def delete_team(team_id, tournament_name):
    """Supprime une équipe d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            team = session.query(Team).filter_by(
                team_id=team_id,
                tournament_id=tournament.id
            ).first()
            if team:
                session.delete(team)
                _log.info(f"Tournoi '{tournament_name}' : équipe {team_id} supprimée")
            else:
                _log.warning(f"Tournoi '{tournament_name}' : équipe {team_id} introuvable, rien supprimé")


# ======================
# REPARTITION
# ======================

def update_repartition(tournament_name, round_num, table_number, teams):
    """Met à jour la répartition des équipes pour un round"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            repartition = Repartition(
                tournament_id=tournament.id,
                round=round_num,
                tablenumber=table_number,
                teams=teams
            )
            session.add(repartition)


def check_repartition(tournament_name):
    """Vérifie si une répartition existe pour un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if not tournament:
            return None
        
        repartition = session.query(Repartition).filter_by(
            tournament_id=tournament.id
        ).first()
        return (repartition.round,) if repartition else None


def clear_repartition(tournament_name):
    """Supprime les répartitions d'un tournoi (les autres tournois ne sont pas touchés)"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            session.query(Repartition).filter_by(tournament_id=tournament.id).delete()


def get_repartition(tournament, round_num):
    """Récupère la répartition d'un tournois pour un round"""
    with get_session() as session:
        repartitions = session.query(Repartition).filter_by(tournament_id=tournament, round=round_num).all()
        # convert to tuples for compatibility with previous implementation
        return [(r.tournament_id, r.round, r.tablenumber, r.teams) for r in repartitions]


# ====================== #
#        POINTS          #
# ====================== #

def save_points(tournament_name, round_num, team_id, points):
    """Sauvegarde les points d'une équipe pour un round, en remplaçant si déjà existant"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if not tournament:
            _log.warning(f"Points non enregistrés, tournoi introuvable : '{tournament_name}'")
            return

        existing = session.query(TeamPoints).filter_by(
            tournament_id=tournament.id,
            round_id=round_num,
            team_id=team_id
        ).first()

        if existing:
            _log.debug(f"Tournoi '{tournament_name}' partie {round_num} équipe {team_id} : points modifiés {existing.points} -> {points}")
            existing.points = points 
        else:
            _log.debug(f"Tournoi '{tournament_name}' partie {round_num} équipe {team_id} : {points} points")
            team_points = TeamPoints(
                tournament_id=tournament.id,
                round_id=round_num,
                team_id=team_id,
                points=points
            )
            session.add(team_points)

        session.commit()

def clear_points():
    """Supprime tous les points"""
    with get_session() as session:
        session.query(TeamPoints).delete()


def get_points(tournament_name, team_id):
    """Récupère tous les points d'une équipe dans un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if not tournament:
            return []
        
        points = session.query(TeamPoints.points).filter_by(
            tournament_id=tournament.id,
            team_id=team_id
        ).all()
        return points


# ======================
# RANKING
# ======================

def save_ranking(tournament_name, team_id, points):
    """Sauvegarde le classement d'une équipe"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            ranking = Ranking(
                tournament_id=tournament.id,
                team_id=team_id,
                points=points
            )
            session.add(ranking)


def get_ranking(tournament_name):
    """Récupère le classement d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if not tournament:
            return []
        
        rankings = session.query(Ranking.team_id, Ranking.points).filter_by(
            tournament_id=tournament.id
        ).order_by(Ranking.points.desc()).all()
        return [(r.team_id, r.points) for r in rankings]


def clear_previous_ranking(tournament_name):
    """Supprime le classement précédent d'un tournoi"""
    with get_session() as session:
        tournament = session.query(Tournament).filter_by(name=tournament_name).first()
        if tournament:
            session.query(Ranking).filter_by(tournament_id=tournament.id).delete()


# ======================
# RESET
# ======================

def reset_database():
    """Supprime toutes les données (tournois, équipes, points, classements, répartitions).

    Tout se fait dans une seule transaction : en cas d'erreur, rien n'est supprimé.
    """
    with get_session() as session:
        # Children first, so foreign keys are never violated
        for table in reversed(Base.metadata.sorted_tables):
            session.execute(table.delete())
    _log.warning("Base de données réinitialisée : toutes les données ont été supprimées")
