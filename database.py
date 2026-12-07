import sqlite3
from typing import Optional

from check_db import conexiune


def init_db():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")
    conexiune.execute("""
                                CREATE TABLE IF NOT EXISTS competitions
                                (
                                    id
                                    INTEGER
                                    PRIMARY
                                    KEY
                                    AUTOINCREMENT,
                                    name
                                    TEXT
                                    NOT
                                    NULL,
                                    country
                                    TEXT
                                    NOT
                                    NULL,
                                    type
                                    TEXT
                                    NOT
                                    NULL
                                )
                                """)
    conexiune.execute("""
    CREATE TABLE IF NOT EXISTS teams(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    competition_id INTEGER NOT NULL,
    FOREIGN KEY (competition_id) REFERENCES competitions(id))
    """)
    conexiune.execute("""
    CREATE TABLE IF NOT EXISTS players(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    position TEXT NOT NULL,
    shirt_number INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    FOREIGN KEY (team_id) REFERENCES teams(id))
    """)

    conexiune.execute("""
    CREATE TABLE IF NOT EXISTS matches(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_date TEXT NOT NULL,
    home_score INTEGER NOT NULL DEFAULT 0,
    away_score INTEGER NOT NULL DEFAULT 0,
    competition_id INTEGER NOT NULL,
    home_team_id INTEGER NOT NULL,
    away_team_id INTEGER NOT NULL,
    FOREIGN KEY(competition_id) REFERENCES competitions(id),
    FOREIGN KEY (home_team_id) REFERENCES teams(id),
    FOREIGN KEY (away_team_id) REFERENCES teams(id),
    CHECK (home_team_id != away_team_id))""")

    conexiune.execute("""
                      CREATE TABLE IF NOT EXISTS transfers
                      (
                          id
                          INTEGER
                          PRIMARY
                          KEY
                          AUTOINCREMENT,
                          player_id
                          INTEGER
                          NOT
                          NULL,
                          old_team_id
                          INTEGER
                          NOT
                          NULL,
                          new_team_id
                          INTEGER
                          NOT
                          NULL,
                          transfer_fee
                          REAL
                          NOT
                          NULL,
                          transfer_type
                          TEXT
                          NOT
                          NULL,
                          transfer_date
                          TEXT
                          NOT
                          NULL,

                          FOREIGN
                          KEY
                      (
                          player_id
                      ) REFERENCES players
                      (
                          id
                      ),
                          FOREIGN KEY
                      (
                          old_team_id
                      ) REFERENCES teams
                      (
                          id
                      ),
                          FOREIGN KEY
                      (
                          new_team_id
                      ) REFERENCES teams
                      (
                          id
                      ),
                          CHECK
                      (
                          new_team_id
                          !=
                          old_team_id
                          AND
                          transfer_fee
                          >=
                          0
                      )
                          )
                      """)

    conexiune.commit()
    conexiune.close()


init_db()

def get_transfers():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    try:
        rezultat = conexiune.execute("""
                                     SELECT *
                                     FROM transfers
                                     """)

        transfers = rezultat.fetchall()
        return [dict(rand) for rand in transfers]
    finally:
        conexiune.close()

def get_competitions():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    try:
        rezultat = conexiune.execute("""
        SELECT *
        FROM competitions
        """)

        competitii = rezultat.fetchall()
        return [dict(rand) for rand in competitii]

    finally:
        conexiune.close()



def add_competition(name: str, country: str, type: str):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    INSERT INTO competitions(name, country, type)
    VALUES (?, ?, ? )
    """, (name, country, type))
    conexiune.commit()
    competition_id = rezultat.lastrowid
    conexiune.close()
    return competition_id


def search_competitions(country: str):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
    SELECT *
    FROM competitions
    WHERE country == ?
    """, (country,))
    competitii = rezultat.fetchall()
    conexiune.close()
    return [dict(rand) for rand in competitii]

def get_competition_by_id(competition_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
    SELECT *
    FROM competitions
    WHERE id == ?
    """, (competition_id,))
    competitii = rezultat.fetchone()
    conexiune.close()
    if competitii is None:
        return None
    else:
        return dict(competitii)


def update_competition(competition_id: int, name: str, country: str, type: str):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    UPDATE competitions
    SET name = ?,
        country = ?,
        type = ?
    WHERE id == ?
    """, (name, country, type,competition_id))
    conexiune.commit()
    row_count = rezultat.rowcount
    conexiune.close()
    if row_count == 0:
        return False
    else:
        return True

def delete_competition(competition_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    DELETE FROM competitions
    WHERE id == ?
                              """,(competition_id,))
    conexiune.commit()
    row_count = rezultat.rowcount
    conexiune.close()
    if row_count == 0:
        return False
    else:
        return True

def add_team(name: str, country: str, competition_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    INSERT INTO teams (name, country, competition_id)
    VALUES (?, ?, ?)
    """,(name, country, competition_id))
    conexiune.commit()
    teams_id = rezultat.lastrowid
    conexiune.close()
    return teams_id

def get_teams():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    SELECT *
    FROM teams
    """)
    teams = rezultat.fetchall()
    conexiune.close()
    return [dict(rand) for rand in teams]


def get_team_by_id(team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
                                 SELECT *
                                 FROM teams
                                 WHERE id == ?
                                 """, (team_id,))
    teams = rezultat.fetchone()
    conexiune.close()
    if teams is None:
        return None
    else:
        return dict(teams)


def search_teams(
    country: str | None = None,
    competition_id: int | None = None
):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row

    conditii = []
    valori = []

    if country is not None:
        conditii.append("country = ?")
        valori.append(country)

    if competition_id is not None:
        conditii.append("competition_id = ?")
        valori.append(competition_id)

    sql = "SELECT * FROM teams"

    if conditii:
        sql += " WHERE " + " AND ".join(conditii)

    rezultat = conexiune.execute(sql, valori)

    teams = rezultat.fetchall()
    conexiune.close()

    return [dict(rand) for rand in teams]

def update_team(team_id: int, name: str, country: str, competition_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    conexiune.execute("PRAGMA foreign_keys = ON")

    rezultat = conexiune.execute("""
    UPDATE teams
    SET name = ?,
        country = ?,
        competition_id = ?
    WHERE id == ?
    """, (name, country, competition_id, team_id))
    conexiune.commit()
    row_count = rezultat.rowcount
    conexiune.close()
    if row_count == 0:
        return False
    else:
        return True

def delete_team(team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    DELETE FROM teams
        WHERE id == ?
    """,(team_id,))
    conexiune.commit()
    row_count = rezultat.rowcount
    conexiune.close()
    if row_count == 0:
        return False
    else:
        return True

def get_teams_with_competitions():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    SELECT teams.id, teams.name, teams.country, teams.competition_id, 
           competitions.name AS competition_name
    FROM competitions
    INNER JOIN teams
    ON teams.competition_id = competitions.id
    """)
    coloane = [coloana[0] for coloana in rezultat.description]
    final_result = rezultat.fetchall()
    conexiune.close()
    return [
        dict(zip(coloane, rand))
        for rand in final_result
    ]

def search_teams_by_competition(competition_name: str):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")

    rezultat = conexiune.execute("""
        SELECT
            teams.id,
            teams.name,
            teams.country,
            teams.competition_id,
            competitions.name AS competition_name
        FROM competitions
        INNER JOIN teams
            ON teams.competition_id = competitions.id
        WHERE competitions.name = ?
    """, (competition_name,))

    coloane = [coloana[0] for coloana in rezultat.description]
    final_result = rezultat.fetchall()
    conexiune.close()

    return [
        dict(zip(coloane, rand))
        for rand in final_result
    ]

def competition_exists(competition_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT *
    FROM  competitions
    WHERE id = ?
    """, (competition_id,))
    rand = rezultat.fetchone()
    conexiune.close()
    if rand is None:
        return False
    else:
        return True

def team_exists(name: str, competition_id: int, exclude_team_id: int | None = None):
    conexiune = sqlite3.connect("football_stats.db")

    if exclude_team_id is None:
        rezultat = conexiune.execute("""
        SELECT *
        FROM teams
        WHERE name = ?
            AND competition_id = ?
        """, (name, competition_id))
    else:
        rezultat = conexiune.execute("""
        SELECT *
        FROM teams
        WHERE name = ?
            AND competition_id = ?
            AND id != ?
        """, (name, competition_id, exclude_team_id))

    rand = rezultat.fetchone()
    conexiune.close()

    return rand is not None

def team_exists_by_id(team_id: int):
    conexiune = sqlite3.connect("football_stats.db")

    rezultat = conexiune.execute("""
    SELECT id
    FROM teams
    WHERE id = ?
    """, (team_id,))

    rand = rezultat.fetchone()
    conexiune.close()

    return rand is not None


def competition_exists_by_details(
    name: str,
    country: str,
    competition_type: str,
    exclude_competition_id: int | None = None
):
    conexiune = sqlite3.connect("football_stats.db")

    if exclude_competition_id is None:
        rezultat = conexiune.execute("""
            SELECT id
            FROM competitions
            WHERE name = ?
              AND country = ?
              AND type = ?
        """, (name, country, competition_type))
    else:
        rezultat = conexiune.execute("""
            SELECT id
            FROM competitions
            WHERE name = ?
              AND country = ?
              AND type = ?
              AND id != ?
        """, (
            name,
            country,
            competition_type,
            exclude_competition_id
        ))

    rand = rezultat.fetchone()
    conexiune.close()

    return rand is not None


def add_player(name:str, age:int, position:str, shirt_number: int, team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    INSERT INTO players (name, age, position, shirt_number, team_id) 
    VALUES (?, ?, ?, ?, ?)""", (name, age, position, shirt_number, team_id))
    conexiune.commit()
    players_id = rezultat.lastrowid
    conexiune.close()
    return players_id

def get_players():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
                                 SELECT *
                                 FROM players
                                 """)
    players = rezultat.fetchall()
    conexiune.close()
    return [dict(rand) for rand in players]

def get_player_by_id(player_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
    SELECT * 
    FROM players
        WHERE id = ?
    """, (player_id,))
    players = rezultat.fetchone()
    conexiune.close()
    if players is not None:
        return dict(players)
    else:
        return None

def search_players_by_position(position:str):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
    SELECT *
    FROM players
        WHERE position = ?
    """, (position,))
    players = rezultat.fetchall()
    conexiune.close()
    return [dict(rand) for rand in players]

def delete_player(player_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    DELETE FROM players
    WHERE id == ?
    """, (player_id,))
    conexiune.commit()
    players = rezultat.rowcount
    conexiune.close()
    return players > 0

def update_players(player_id: int, name: str, age: int, position: str, shirt_number: int, team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    UPDATE players
    SET 
        name = ?,
        age = ?,
        position = ?,
        shirt_number = ?,
        team_id = ?
    WHERE id = ?
    """, (name, age, position, shirt_number, team_id, player_id))
    conexiune.commit()
    players = rezultat.rowcount
    conexiune.close()
    if players == 0:
        return False
    else:
        return True


def check_player_exists(shirt_number: int, team_id: int, exclude_player_id: Optional = None):
    conexiune = sqlite3.connect("football_stats.db")
    if exclude_player_id is None:
        rezultat = conexiune.execute("""
        SELECT *
        FROM players
        WHERE shirt_number = ?
        AND team_id = ?
        """, (shirt_number, team_id))
    else:
        rezultat = conexiune.execute("""
                                     SELECT *
                                     FROM players
                                     WHERE shirt_number = ?
                                       AND team_id = ?
                                       AND id != ?
                                     """, (shirt_number, team_id, exclude_player_id))

    players = rezultat.fetchone()
    conexiune.close()

    return players is not None

def team_has_players(team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT 1
    FROM players
    WHERE team_id = ?
    LIMIT 1
    """, (team_id,))

    players = rezultat.fetchone()
    conexiune.close()
    return players is not None

def competition_has_teams(competition_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT 1 
    FROM teams
    WHERE competition_id = ?
        LIMIT 1
    """, (competition_id,))

    competition = rezultat.fetchone()
    conexiune.close()
    return competition is not None

def add_match(competition_id:int, home_team_id:int, away_team_id:int, match_date:str, home_score:int, away_score: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    INSERT INTO matches(competition_id, home_team_id, away_team_id, match_date, home_score, away_score)
    VALUES (?, ?, ?, ?, ?, ?)
    """,(competition_id, home_team_id, away_team_id, match_date, home_score, away_score))

    matches = rezultat.lastrowid
    conexiune.commit()
    conexiune.close()
    return matches


def match_competition_exists(competition_id:int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT 1
    FROM competitions
        WHERE id = ?
    """, (competition_id,))

    matches = rezultat.fetchone()
    conexiune.close()
    return matches is not None

def match_home_team_exists(home_team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT 1 
    FROM teams
        WHERE id = ?
    """,(home_team_id,))

    matches = rezultat.fetchone()
    conexiune.close()
    return matches is not None

def match_away_team_exist(away_team_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT 1
    FROM teams
        WHERE id = ?
    """,(away_team_id,))

    matches = rezultat.fetchone()
    conexiune.close()
    return matches is not None

def teams_belong_to_competition(competition_id: int, home_team_id: int, away_team_id: int):
    conexiune=sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    SELECT COUNT(*)
    FROM teams
    WHERE competition_id = ?
     AND  id IN (?, ?)
    """,(competition_id, home_team_id, away_team_id))

    match = rezultat.fetchone()
    conexiune.close()
    if match[0] == 2:
        return True

    return False


def get_matches():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
    SELECT *
    FROM matches
    """)

    matches = rezultat.fetchall()
    conexiune.close()
    return [dict(rand) for rand in matches]


def get_match_by_id(match_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row
    rezultat = conexiune.execute("""
    SELECT *
    FROM matches
    WHERE id = ?
    """, (match_id,))

    matches = rezultat.fetchone()
    conexiune.close()

    if matches is not None:
        return dict(matches)
    else:
        return None


def update_match(match_id: int, competition_id: int, home_team_id: int, away_team_id: int, match_date: str,
                 home_score: int, away_score: int):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")
    rezultat = conexiune.execute("""
    UPDATE matches
    SET 
        competition_id = ?,
        home_team_id = ?,
        away_team_id = ?,
        match_date = ?,
        home_score = ?, 
        away_score = ?
    WHERE id = ?
    """, (competition_id, home_team_id, away_team_id, match_date, home_score, away_score, match_id))

    conexiune.commit()
    match = rezultat.rowcount
    conexiune.close()

    return match > 0

def delete_match(match_id: int):
    conexiune = sqlite3.connect("football_stats.db")
    rezultat = conexiune.execute("""
    DELETE 
    FROM matches
        WHERE id = ?
    """, (match_id,))
    conexiune.commit()
    match = rezultat.rowcount
    conexiune.close()

    return match > 0


def get_matches_with_details():
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.row_factory = sqlite3.Row

    rezultat = conexiune.execute("""
        SELECT home.name AS home_team_name,
            away.name AS away_team_name,
            c.name AS competition_name,
            m.id,
            m.match_date,
            m.home_score,
            m.away_score
        FROM matches AS m
        JOIN teams AS home
            ON m.home_team_id = home.id
        JOIN teams AS away
            ON m.away_team_id = away.id
        JOIN competitions AS c
            ON m.competition_id = c.id
            
    """)

    matches = rezultat.fetchall()
    conexiune.close()
    return [dict(rand) for rand in matches]


def transfer_player(
    player_id: int,
    old_team_id: int,
    new_team_id: int,
    transfer_fee: float,
    transfer_type: str,
    transfer_date: str
):
    conexiune = sqlite3.connect("football_stats.db")
    conexiune.execute("PRAGMA foreign_keys = ON")

    try:
        result = conexiune.execute("""
            UPDATE players
            SET team_id = ?
            WHERE id = ?
              AND team_id = ?
        """, (new_team_id, player_id, old_team_id))

        if result.rowcount == 0:
            conexiune.rollback()
            return False

        conexiune.execute("""
            INSERT INTO transfers (
                player_id,
                old_team_id,
                new_team_id,
                transfer_fee,
                transfer_type,
                transfer_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            player_id,
            old_team_id,
            new_team_id,
            transfer_fee,
            transfer_type,
            transfer_date
        ))

        conexiune.commit()
        return True

    except sqlite3.Error:
        conexiune.rollback()
        raise

    finally:
        conexiune.close()
