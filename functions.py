import aiohttp
import asyncio
import database as d

from bs4 import BeautifulSoup
import csv

import config

async def fetch(session, url):
    async with session.get(url, timeout=30) as resp:
        return await resp.text()

async def soup(html):
    soup = BeautifulSoup(html, "lxml")
    return soup

async def get_player_rank(teams):

    async def create_session():
        connector = aiohttp.TCPConnector(limit=10)
        async with aiohttp.ClientSession(connector=connector) as session:
            for team in teams:    
                for player in team.players:
                    if player.platform is None:
                        continue
                    try:
                        player.rank = d.checkMMR(str(player.platform_id))
                    except:
                        player.rank = None
                    
                    if player.rank is None or len(player.rank) == 0 or player.rank == 0:
                        url = f"https://rocketleague.tracker.network/profile/{player.platform}/{player.platform_id}"
                        html = await fetch(session, url)
                        soupy = await soup(html)
                        player.parse_rank(soupy)
                        d.add_player(player)
                    else:
                        player.rank = player.rank[0]['peak_MMR']
            return await session.close()

    await create_session()
    return teams
    
    
    # Probably want to switch to using asyncio.Semephore(NumberValueHere) async with sem: for constant data retreival


def seed_data_csv(teams):
    with open('seeds.csv', 'w', newline='') as csvfile:
        titles = ['Seed', 'Team Name', 'Average Rank', 'Player Name', 'Player Rank', 'Player Platform', 'Player Platform ID']
        writer = csv.writer(csvfile)
    
        writer.writerow(titles)
        for team in teams:
            for player in team.players:
                writer.writerow([team.seed, team.name, team.rankavg, player.name, player.rank, player.platform, f"https://rocketleague.tracker.network/profile/{player.platform}/{player.platform_id}"])
        
    return