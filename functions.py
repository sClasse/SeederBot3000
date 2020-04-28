import aiohttp
import asyncio

from bs4 import BeautifulSoup

import csv
import config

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

    # Check for displayed reward level table or not
    try:
        table = (
            soupy.find("div", id=config.current_season)
            .select("table")[1]
            .find_next("tbody")
        )
    except:
        table = (
            soupy.find("div", id=config.current_season)
            .select("table")[0]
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


async def player_url(teams):
    for team in teams:
        for player in team["Players"]:
            # Checking if the player is using a steam, psn, or xboxlive account.
            # Player ID index start removes "xboxlive: ", "psn: ", or "steam: "
            if player["connectedAccounts"] is None:
                player["URL"] = None
            elif "switch" in player["connectedAccounts"]:
                player["URL"] = None
            elif "steam" in player["connectedAccounts"]:
                player[
                    "URL"
                ] = f'https://rocketleague.tracker.network/profile/steam/{player["connectedAccounts"]["steam"]["value"]}'
            elif "psn" in player["connectedAccounts"]:
                player[
                    "URL"
                ] = f'https://rocketleague.tracker.network/profile/ps/{player["connectedAccounts"]["psn"]["value"]}'
            elif "xboxlive" in player["connectedAccounts"]:
                player[
                    "URL"
                ] = f'https://rocketleague.tracker.network/profile/xbox/{player["connectedAccounts"]["xboxlive"]["value"]}'
    return teams


async def scrape_web(teams):
    teams = await player_url(teams)

    async def create_session():
        connector = aiohttp.TCPConnector(limit=10)
        async with aiohttp.ClientSession(connector=connector) as session:
            for team in teams:    
                for player in team["Players"]:
                    if player["URL"] is None:
                        player["Rank"] = "No ID found."
                        continue
                    html = await fetch(session, player["URL"])
                    soupy = await soup(html)
                    await parse_rank(soupy, player)
            return await session.close()

    await create_session()
    return teams


async def average(teams):
    for team in teams:
        team["Average"] = 0
        for player in team["Players"]:
            # Check for a player with an invalid ID.
            if isinstance(player["Rank"], int):
                team["Average"] += player["Rank"]
            # Assign default value for players with no rank value in the standard playist.
            else:
                team["Average"] += 950
        team["Average"] = int(team["Average"] / len(team["Players"]))
    return teams

    
# This is used for sorting the players alphabetically by their teams. In order to
# make average calc easier. 
# Not needed anymore since I have API access.
def sort(players):
    players = sorted(players, key=lambda i: (i["Team"]))
    return players
    
# This is used for wrting the new csv file with the manipulated data and 
# uploading it to discord for the user to download.
# No longer needed since I have API access.
def output(players):
    with open("Seeded.csv", "w", newline="") as new_file:
        fieldnames = ["Name", "Team", "ID", "Rank", "Team Average", "URL"]

        csv_writer = csv.DictWriter(new_file, fieldnames=fieldnames)

        csv_writer.writeheader()

        for item in players:
            csv_writer.writerow(item)
    return

def parse_csv(file_location):
    '''
    This function will parse the csv file from the attendee list from smash.gg
    Not used anymore since I have access to the API now. 
    '''
    with open(file_location, "r") as csv_file:
        csv_reader = csv.DictReader(csv_file)

        # Create a list to store each player's data
        players = []

        for line in csv_reader:
            # Store relevant individual player data.
            # Inc_Team removes "Accepted: " from the string.
            player = {
                "Name": line["Short GamerTag"],
                "Team": line["The Takeoff Qualifier #1 Completed Team"],
                "ID": line["Connect"].split(",")[0],
            }

            players.append(player)

        # If the player is not signed up on a team, delete that player from the list.
        players[:] = [player for player in players if player["Team"]]
    return players