import discord
from discord.ext import commands
from datetime import date

import smashapi as s
import config
import asyncio
import functions as f
import player as p
import team as t

class Seeder(commands.Cog, name="SeederCog"):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def seed(self, ctx):
        """This command will start and finish the automated seeding process"""

        await ctx.send("Please send the Phase ID number. This should be a six digit number found within the URL of the bracket OR under the -Pools and Seeding- tab URL.")
        await ctx.send("Using the BRACKET url: **801113** <https://smash.gg/tournament/event-name/events/event/brackets/801113/1144897>")
        await ctx.send("Using the POOLS AND SEEDING tab: **801113** <https://smash.gg/admin/tournament/event/seeding/477957/801113>")
   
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
            players = []
            for item in node["entrant"]["participants"]:
                if item["connectedAccounts"] is None:
                    players.append(p.Player(item["gamerTag"], "None"))
                    continue
                players.append(p.Player(item["gamerTag"], 
                item["connectedAccounts"]))
                
            teams.append(t.Team(node["entrant"]["name"], 
            node["seedNum"], node["id"], 
            players))
        
        await ctx.send("Starting to parse MMR...", delete_after=10.0,)
        await ctx.send("This may take up to 10 minutes. Please be patient. An error message will be posted if something goes wrong.", delete_after=120.0,)

        try:
            teams = await f.get_player_rank(teams)
        except:
            await ctx.send("An error occured while scraping data. Please notify Classe.", delete_after=10.0,)
        
        await ctx.send("Calculating average MMR per team...", delete_after=10.0,)
        try:
            for team in teams:
                team.average()
        except:
            await ctx.send("An error occured while averaging teams MMR. Please notify Classe.", delete_after=5.0,)
        
        await ctx.send("Organizing new seeds...", delete_after=10.0,)
        count = 1
        teams = sorted(teams, key=lambda i: (i.rankavg), reverse=True)
        for team in teams:
            team.seed = count
            count += 1
        
        await ctx.send("Planting new seeds...", delete_after=10.0,)
        seeds = []
        for team in teams:
            seeds.append({
                "seedId": team.seedID,
                "seedNum": team.seed
            })
            
            # Check for large difference in rank from highest and lowest players on a team.
            rank_disparity = []
            for player in team.players:
                if player.platform is None:
                    await ctx.send(f"**{player.name}** does not have a platform linked. Unable to check MMR. Double check seed placement for Team: __{team.name}__.")
                    rank_disparity.append(0)
                    continue
                rank_disparity.append(player.rank)
            if (max(rank_disparity) - min(rank_disparity)) >= 200:
                await ctx.send(f"There are players on Team: **{team.name}** that have rank disparity. Review the spreadsheet for more details.")
                
            f.seed_data_csv(teams)
        
        # Seed the event on smash.gg or post that there was an error.            
        success = s.plantSeeds(phaseId, seeds)
        if success == True:
            await ctx.send(f"{ctx.author.mention} Success! Seeds have been planted.", file=discord.File('seeds.csv'))
        elif success == False:
            await ctx.send(f"{ctx.author.mention} An error occured while uploading seeds. Please notify Classe.", file=discord.File('seeds.csv'))
        else:
            await ctx.send(f"{ctx.author.mention} Something extremely horrible happened. So bad in fact that none of the other error checks captured it. Ping Classe incessantly.")



def setup(bot):
    bot.add_cog(Seeder(bot))

