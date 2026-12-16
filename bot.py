
import discord
from discord.ext import commands, tasks

from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
import database

import re
import os


# ==================================================
# CONFIGURAZIONE
# ==================================================

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))

TZ = ZoneInfo("Europe/Rome")

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# ==================================================
# DATABASE
# ==================================================

database.init_db()


# ==================================================
# CONFIGURAZIONE PUNTUALE
# ==================================================

CATEGORIES = [
    ("color1", "🔥 Primo colore", 1),
    ("color2", "🔥 Secondo colore", 1),
    ("color3", "🟩 Terzo colore", 1),
    ("total", "🏆 Risultato generale", 3)
]


# ==================================================
# LETTURA RISULTATI PAINTSWIRL
# ==================================================

def parse_result(content):

    header = re.search(
        r"PaintSwirl\s*#\d+\s*[—–-]\s*(\d{1,3})\s*/\s*300",
        content,
        re.IGNORECASE
    )

    if not header:
        return None

    total = int(header.group(1))

    if total > 300:
        return None

    scores = None

    for line in content.splitlines()[1:]:

        numbers = re.findall(r"\b\d{1,3}\b", line)

        if len(numbers) >= 3:

            candidate = [int(x) for x in numbers[:3]]

            if all(0 <= x <= 100 for x in candidate):
                scores = candidate
                break

    if scores is None:
        return None

    if sum(scores) != total:
        return None

    return scores, total


# ==================================================
# IMPORTAZIONE RISULTATI DISCORD
# ==================================================

async def import_results(channel, day_filter=None):

    imported = 0

    after = None

    if day_filter:

        local_midnight = datetime.combine(
            datetime.strptime(day_filter, "%Y-%m-%d").date(),
            time.min,
            tzinfo=TZ
        )

        after = (
            local_midnight.astimezone(timezone.utc)
            - timedelta(seconds=1)
        )

    async for message in channel.history(
        limit=None,
        after=after,
        oldest_first=True
    ):

        if message.author.bot:
            continue

        local_date = message.created_at.astimezone(TZ).date()
        day = local_date.isoformat()

        if day_filter and day != day_filter:
            continue

        parsed = parse_result(message.content)

        if not parsed:
            continue

        scores, total = parsed

        saved = database.save_result(
            message_id=message.id,
            day=day,
            user_id=message.author.id,
            username=message.author.display_name,
            scores=scores,
            total=total
        )

        if saved:
            imported += 1

    return imported


# ==================================================
# ASSEGNAZIONE PUNTI
# ==================================================

def award_daily_points(day):

    players = database.get_daily_players(day)

    if not players:
        database.save_daily_points(day, [])
        return []

    winners = []

    for field, name, points in CATEGORIES:

        best_score = max(
            player[field] for player in players
        )

        category_winners = [
            player
            for player in players
            if player[field] == best_score
        ]

        winners.append({
            "name": name,
            "field": field,
            "score": best_score,
            "points": points,
            "winners": category_winners
        })

    database.save_daily_points(day, winners)

    return winners


# ==================================================
# CLASSIFICA GIORNALIERA
# ==================================================

def build_daily_leaderboard(day):

    players = database.get_daily_players(day)

    if not players:

        return (
            f"🎨 **PAINTSWIRL DAILY — {day}**\n\n"
            "Nessun risultato trovato oggi!"
        )

    winners = award_daily_points(day)

    lines = [
        f"🎨 **PAINTSWIRL DAILY — {day}**",
        "",
        f"👥 Partecipanti: **{len(players)}**",
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "🏆 **VINCITORI DEL GIORNO**",
        ""
    ]

    for item in winners:

        names = ", ".join(
            f"**{p['username']}**"
            for p in item["winners"]
        )

        score = item["score"]

        if item["field"] == "total":
            score = f"{score}/300"

        lines.append(
            f"{item['name']}: {names} — **{score}** "
            f"(+{item['points']} punti)"
        )

    lines.extend([
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "💀 **PEGGIORI RISULTATI**",
        ""
    ])

    for field, name, points in CATEGORIES:

        worst_score = min(
            player[field] for player in players
        )

        losers = [
            player
            for player in players
            if player[field] == worst_score
        ]

        names = ", ".join(
            f"**{p['username']}**"
            for p in losers
        )

        score = worst_score

        if field == "total":
            score = f"{score}/300"

        lines.append(
            f"{name}: {names} — **{score}**"
        )

    lines.extend([
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "⭐ **PUNTI ASSEGNATI OGGI**",
        ""
    ])

    daily_points = {}

    for item in winners:

        for player in item["winners"]:

            uid = player["user_id"]

            if uid not in daily_points:
                daily_points[uid] = {
                    "username": player["username"],
                    "points": 0
                }

            daily_points[uid]["points"] += item["points"]

    sorted_points = sorted(
        daily_points.values(),
        key=lambda x: x["points"],
        reverse=True
    )

    for player in sorted_points:

        lines.append(
            f"• {player['username']}: "
            f"**+{player['points']} punti**"
        )

    lines.extend([
        "",
        "🎨 https://paintswirl.com/"
    ])

    return "\n".join(lines)


# ==================================================
# CLASSIFICA GENERALE
# ==================================================

def build_general_leaderboard():

    rows = database.get_general_leaderboard()

    if not rows:

        return (
            "🏆 **PAINTSWIRL — CLASSIFICA GENERALE**\n\n"
            "Ancora nessun punto assegnato!"
        )

    lines = [
        "🏆 **PAINTSWIRL — CLASSIFICA GENERALE**",
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "⭐ **TOP PLAYERS**",
        ""
    ]

    position = 0
    previous_points = None

    for index, (user_id, username, points) in enumerate(
        rows,
        start=1
    ):

        if points != previous_points:
            position = index
            previous_points = points

        if position == 1:
            medal = "🥇"
        elif position == 2:
            medal = "🥈"
        elif position == 3:
            medal = "🥉"
        else:
            medal = f"`#{position}`"

        lines.append(
            f"{medal} **{username}** — {points} punti"
        )

    lines.extend([
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        f"👥 Giocatori: **{len(rows)}**",
        "",
        "🎨 https://paintswirl.com/"
    ])

    return "\n".join(lines)


# ==================================================
# PUBBLICAZIONE CLASSIFICA
# ==================================================

async def publish_leaderboard(channel, day=None):

    if day is None:
        day = datetime.now(TZ).date().isoformat()

    await import_results(channel, day)

    leaderboard = build_daily_leaderboard(day)

    await channel.send(leaderboard)


# ==================================================
# COMANDO !IMPORTA
# ==================================================

@bot.command(name="importa")
@commands.has_permissions(administrator=True)
async def importa(ctx):

    channel = await bot.fetch_channel(CHANNEL_ID)

    status = await ctx.send(
        "📥 Importazione di tutti i risultati storici in corso..."
    )

    count = await import_results(channel)

    days = database.get_processed_days()

    for (day,) in days:
        award_daily_points(day)

    await status.edit(
        content=(
            "✅ **Importazione completata!**\n"
            f"📥 Nuovi risultati: **{count}**\n"
            f"📅 Giornate elaborate: **{len(days)}**"
        )
    )


# ==================================================
# COMANDO !CLASSIFICA
# ==================================================

@bot.command(name="classifica")
async def classifica(ctx):

    channel = await bot.fetch_channel(CHANNEL_ID)

    await publish_leaderboard(channel)


# ==================================================
# COMANDO !GENERALE
# ==================================================

@bot.command(name="generale")
async def generale(ctx):

    await ctx.send(
        build_general_leaderboard()
    )


# ==================================================
# AUTOMAZIONE ORE 21:00
# ==================================================

@tasks.loop(
    time=time(
        hour=21,
        minute=0,
        tzinfo=TZ
    )
)
async def daily_leaderboard():

    channel = await bot.fetch_channel(CHANNEL_ID)

    await publish_leaderboard(channel)


@daily_leaderboard.before_loop
async def before_daily():

    await bot.wait_until_ready()


# ==================================================
# EVENTO AVVIO BOT
# ==================================================

@bot.event
async def on_ready():

    print("━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"✅ Bot online: {bot.user}")
    print("🎨 PaintSwirl Leaderboard")
    print("⏰ Classifica giornaliera: 21:00")
    print("━━━━━━━━━━━━━━━━━━━━━━━━")

    if not daily_leaderboard.is_running():
        daily_leaderboard.start()


# ==================================================
# GESTIONE ERRORI COMANDI
# ==================================================

@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.MissingPermissions):

        await ctx.send(
            "❌ Non hai i permessi per utilizzare questo comando."
        )

    elif isinstance(error, commands.CommandNotFound):

        pass

    else:

        print(f"Errore comando: {error}")

        await ctx.send(
            "❌ Si è verificato un errore durante il comando."
        )


# ==================================================
# AVVIO
# ==================================================

if not TOKEN:
    raise RuntimeError(
        "❌ DISCORD_TOKEN non trovato nel file .env"
    )

if not CHANNEL_ID:
    raise RuntimeError(
        "❌ CHANNEL_ID non trovato nel file .env"
    )


bot.run(TOKEN)
