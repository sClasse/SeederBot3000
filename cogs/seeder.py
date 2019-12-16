#TODO Create status messages along the way such as: seeding complete, uploading seeds, etc.
import discord
from discord.ext import commands
from datetime import date

import smashapi as s
import config
import asyncio
import functions as f


'''async def is_seeder(ctx):
# This function is used to check if a user has the authorized role id to use the bot.
# I may remove this role id check function and switch to checking a users permissions.
    for role in ctx.author.roles:
        if role.id == config.seeder_role:
            return True
    return False'''


class Seeder(commands.Cog, name="SeederCog"):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def seed(self, ctx):
        """This command will start and finish the automated seeding process"""

        await ctx.send("Please send the Phase ID number. This should be a six digit number found within the URL of the bracket or under the -Pools and Seeding- tab URL.")
        await ctx.send("Using the following URL the phase id would be 706845. https://smash.gg/tournament/crimson-wings-weekly-6/events/crimson-wings-weekly/brackets/706845/1144897")
    # Check to see if the the author and channel id match where the bot sent the message.
        def check_attachment(m):
            return m.author.id == ctx.author.id and m.channel.id == ctx.channel.id
    # Look for a response from the user who used the command. 
        try:
            phaseId = await self.bot.wait_for(
                "message", check=check_attachment, timeout=120.0
            )
        except asyncio.TimeoutError:
            await ctx.send(
                f"{ctx.author.mention} Took too long. Please try again."
            )
            return
    
        phaseId = int(phaseId.content)
        seeds = s.findSeeds(phaseId)
        today = date.today()
        today = today.strftime("%b-%d-%Y")
    
    # Save the Raw json data to avoid re downloading it if needed.
        '''await with open(f"RawJSON/{phaseId.author.name}_{today}.json", w) as file
            json.dumps(seeds, file)'''
    
    # Breakdown data into more managable parts.
        nodes = seeds["data"]["phase"]["seeds"]["nodes"]
    
    # Grab the total number of seeds.
        total_seeds = seeds["data"]["phase"]["seeds"]["pageInfo"]["total"]
        
    # Separate playes and teams to make manipulation easier. 
        players = []
        teams = []
# I think I should just make this a class with it's own methods.
        print(nodes)
        team = {}
        for node in nodes:
            team["Name"] = node["entrant"]["name"]
            team["Seed"] = node["seedNum"]
            team["SeedID"] = node["id"]
            team["Players"] = node["entrant"]["participants"]
            team["Average"] = None
            teams.append(team)
        
        print("Starting web scraping player data...")
        teams = await f.scrape_web(teams)
        print("Web Scraping complete!")
        
        print("Starting team average calculation...")
        teams = await f.average(teams)
        print("Average calculation completed for all teams.")
        
        print("Organizing new seeds...")
        count = 0
        teams = sorted(teams, key=lambda i: (i["Average"]))
        for team in teams:
            team["Seed"] = count
            count += 1
        print("Success, seeds organized.")
        
        print("Starting to plant the new seeds...")
        seeds = []
        for team in teams:
            seeds.append({
                "seedId": team["SeedID"],
                "seedNum": team["Seed"]
            })
        s.plantSeeds(phaseId, seeds)
        await ctx.send(
                f"{ctx.author.mention} Success! Seeds have been planted."
            )


def setup(bot):
    bot.add_cog(Seeder(bot))

