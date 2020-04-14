import discord
from discord.ext import commands
from datetime import date

import smashapi as s
import config
import asyncio
import functions as f


class Seeder(commands.Cog, name="SeederCog"):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def seed(self, ctx):
        """This command will start and finish the automated seeding process"""

        await ctx.send("Please send the Phase ID number. This should be a six digit number found within the URL of the bracket or under the -Pools and Seeding- tab URL.")
        await ctx.send("Using the following URL the phase id would be **706845**. <https://smash.gg/tournament/crimson-wings-weekly-6/events/crimson-wings-weekly/brackets/706845/1144897>")
   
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
        total = s.totalNumPages(phaseId)
        page = 1
        teams = []
        while page <= total:
            seeds = s.findSeeds(phaseId, page)
            page += 1
            for node in seeds:
                team = {}
                team["Name"] = node["entrant"]["name"]
                team["Seed"] = node["seedNum"]
                team["SeedID"] = node["id"]
                team["Players"] = node["entrant"]["participants"]
                team["Average"] = None
                teams.append(team)
        
        await ctx.send("Starting to scrape data...", delete_after=5.0,)
        await ctx.send("This may take up to 10 minutes. Please be patient. An error message will be posted if something goes wrong.", delete_after=600.0,)
        try:
            teams = await f.scrape_web(teams)
        except:
            await ctx.send("An error occured while scraping data. Please notify Classe.", delete_after=5.0,)
        
        await ctx.send("Calculating average MMR per team...", delete_after=5.0,)
        try:
            teams = await f.average(teams)
        except:
            await ctx.send("An error occured while averaging teams MMR. Please notify Classe.", delete_after=5.0,)
        
        await ctx.send("Organizing new seeds...", delete_after=5.0,)
        count = 1
        teams = sorted(teams, key=lambda i: (i["Average"]), reverse=True)
        for team in teams:
            team["Seed"] = count
            count += 1
        
        await ctx.send("Planting new seeds...", delete_after=5.0,)
        seeds = []
        for team in teams:
            seeds.append({
                "seedId": team["SeedID"],
                "seedNum": team["Seed"]
            })
        success = s.plantSeeds(phaseId, seeds)
        if success == True:
            await ctx.send(f"{ctx.author.mention} Success! Seeds have been planted.")
        elif success == False:
            await ctx.send(f"{ctx.author.mention} An error occured while uploading seeds. Please notify Classe.")
        else:
            await ctx.send(f"{ctx.author.mention} Something extremely horrible happened. So bad in fact that none of the other error checks captured it. Ping Classe incessantly.")



def setup(bot):
    bot.add_cog(Seeder(bot))

