import aiohttp
import asyncio

from bs4 import BeautifulSoup

import csv
import config


def parse_csv(file_location):
    with open(file_location, "r") as csv_file:
        csv_reader = csv.DictReader(csv_file)

        # Create a list to store each player's data
        players = []

        for line in csv_reader:
            # Store relevant individual player data.
            # Inc_Team removes "Accepted: " from the string.
            player = {
                "Name": line["Short GamerTag"],
                "Team": line["Playing with Rockets Completed Team"],
                "Inc_Team": line["Playing with Rockets Incomplete Teams"][10:],
                "ID": line["Connect"],
            }

            players.append(player)

        # If the player is not signed up on a team, delete that player from the list.
        players[:] = [
            player for player in players if player["Team"] or player["Inc_Team"]
        ]
    return players


async def fetch(session, url):
    async with session.get(url, timeout=30) as resp:
        return await resp.text()


async def soup(html):
    soup = BeautifulSoup(html, "lxml")
    return soup


async def parse_rank(soupy, player):
    # Check if the players ID was incorrect or not tracked on TRN.
    if soupy.find("div", id=config.current_season) is None:
        player["Rank"] = "Invalid ID"
        return

    # Check if account is fresh and has no reward level which breaks absolutely everything.
    elif len(soupy.find_all("table", class_="card-table items")) < 2:
        table = (
            soupy.find("div", id=config.current_season)
            .select("table")[0]
            .find_next("tbody")
        )
    else:
        # Find and store the specific table body we need
        table = (
            soupy.find("div", id=config.current_season)
            .select("table")[1]
            .find_next("tbody")
        )

    n = 0
    # Check each <tr> for the standard Standard playlist
    while n < 10:
        # Check if the <tr> is for the Standard playlist
        if (
            table.find_all_next("tr")[n]
            .find_all_next("td")[1]
            .text.strip()
            .startswith("Ranked Standard")
        ):
            # Pull the MMR data for the Standard playlist
            rank = table.find_all_next("tr")[n].find_all_next("td")[3].text
            break
        else:
            n += 1
    # If the Standard playlist isn't found, that player hasn't played the Standard playlist.
    if n == 10:
        player["Rank"] = "Player has not played the Standard Playlist"
        return

    # Remove any excess whitespace from the string
    rank = rank.strip()
    # Remove extra "Standard" text and newline from string
    rank = rank[0:5] if rank[4] != "\n" else rank[0:3]
    # Change rank from string to int
    rank = rank.replace(",", "")
    # Store the Standard MMR value for the player
    player["Rank"] = int(rank)
    return


async def player_url(players):
    for player in players:
        # Checking if the player is using a steam, psn, or xboxlive account.
        # Player ID index start removes "xboxlive: ", "psn: ", or "steam: "
        if player["ID"].startswith("steam"):
            player[
                "URL"
            ] = f'https://rocketleague.tracker.network/profile/steam/{player["ID"][7:]}'
        elif player["ID"].startswith("psn"):
            player[
                "URL"
            ] = f'https://rocketleague.tracker.network/profile/ps/{player["ID"][5:]}'
        elif player["ID"].startswith("xboxlive"):
            player[
                "URL"
            ] = f'https://rocketleague.tracker.network/profile/xbox/{player["ID"][9:]}'
        elif player["ID"] is None:
            player["URL"] = None
    return players


async def scrape_web(players):
    players = await player_url(players)

    async def create_session():
        connector = aiohttp.TCPConnector(limit=10)
        async with aiohttp.ClientSession(connector=connector) as session:
            for player in players:
                if player["URL"] is None:
                    player["Rank"] = "No ID"
                html = await fetch(session, player["URL"])
                soupy = await soup(html)
                await parse_rank(soupy, player)
            return await session.close()

    await create_session()
    return players


def average(players):
    average = []
    counter = 0
    fullteam = False
    for player in players:
        # Check for a player with an invalid ID.
        if isinstance(player["Rank"], int):
            average.append(player["Rank"])
        # Check for a player with an inactive Standard playist
        else:
            average.append(950)

        if player["Team"] is players[-1]["Team"]:
            fullteam = True
        # Check to see if the next players team matches
        elif player["Team"] != players[counter + 1]["Team"]:
            fullteam = True
        # Calculate the average MMR of the team
        if fullteam is True:
            player["Team Average"] = int(sum(average) / len(average))
            average = []
            fullteam = False

        counter += 1
    return players


def sort(players):
    players = sorted(players, key=lambda i: (i["Inc_Team"], i["Team"]))
    return players


def output(players):
    with open("Seeded.csv", "w", newline="") as new_file:
        fieldnames = ["Name", "Team", "Inc_Team", "ID", "Rank", "Team Average", "URL"]

        csv_writer = csv.DictWriter(new_file, fieldnames=fieldnames)

        csv_writer.writeheader()

        for item in players:
            csv_writer.writerow(item)
    return
