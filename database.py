
import sqlite3
import os

DB_NAME = os.getenv("DATABASE_PATH", "paintswirl.sqlite3")


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    with get_connection() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS results (
                message_id INTEGER PRIMARY KEY,
                day TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                color1 INTEGER NOT NULL,
                color2 INTEGER NOT NULL,
                color3 INTEGER NOT NULL,
                total INTEGER NOT NULL
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_results_day
            ON results(day)
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS daily_points (
                day TEXT NOT NULL,
                category TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                points INTEGER NOT NULL,
                PRIMARY KEY (day, category, user_id)
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_points_user
            ON daily_points(user_id)
        """)

        db.commit()


def save_result(message_id, day, user_id, username, scores, total):

    with get_connection() as db:

        cursor = db.execute("""
            INSERT OR IGNORE INTO results
            (message_id, day, user_id, username,
             color1, color2, color3, total)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            message_id,
            day,
            user_id,
            username,
            scores[0],
            scores[1],
            scores[2],
            total
        ))

        db.commit()

        return cursor.rowcount > 0


def get_daily_players(day):

    with get_connection() as db:

        db.row_factory = sqlite3.Row

        rows = db.execute("""
            SELECT *
            FROM results
            WHERE day = ?
            ORDER BY total DESC, message_id DESC
        """, (day,)).fetchall()

    players = {}

    for row in rows:

        uid = row["user_id"]

        if uid not in players:
            players[uid] = dict(row)

    return list(players.values())


def save_daily_points(day, winners):

    with get_connection() as db:

        db.execute("""
            DELETE FROM daily_points
            WHERE day = ?
        """, (day,))

        for category in winners:

            for player in category["winners"]:

                db.execute("""
                    INSERT INTO daily_points
                    (day, category, user_id, username, points)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    day,
                    category["field"],
                    player["user_id"],
                    player["username"],
                    category["points"]
                ))

        db.commit()


def get_general_leaderboard():

    with get_connection() as db:

        return db.execute("""
            SELECT
                user_id,
                username,
                SUM(points) AS total_points
            FROM daily_points
            GROUP BY user_id
            ORDER BY total_points DESC, username ASC
        """).fetchall()


def get_processed_days():

    with get_connection() as db:

        return db.execute("""
            SELECT DISTINCT day
            FROM results
            ORDER BY day
        """).fetchall()
