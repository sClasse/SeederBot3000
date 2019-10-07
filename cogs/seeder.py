import discord
from discord.ext import commands
from datetime import date

import config
import asyncio
import functions as f


async def is_seeder(ctx):
    for role in ctx.author.roles:
        if role.id == config.seeder_role:
            return True
    return False


class Seeder(commands.Cog, name="SeederCog"):
    def __init__(self, bot):
        self.bot = bot

    @commands.check(is_seeder)
    @commands.command()
    async def seed(self, ctx):
        """This command accepts a csv file to use for the seeding process"""

        await ctx.send("Please send the attendee csv file.")

        def check_attachment(m):
            return m.author.id == ctx.author.id and m.channel.id == ctx.channel.id

        try:
            csv_message = await self.bot.wait_for(
                "message", check=check_attachment, timeout=120.0
            )
        except asyncio.TimeoutError:
            await ctx.send(
                f"{ctx.author.mention} Took too long. Please use the command again."
            )
            return

        if not csv_message.attachments:
            await ctx.send(
                f"{ctx.author.mention} You didn't send an attachment. Aborting."
            )
            return

        if not csv_message.attachments[0].filename.endswith(".csv"):
            await ctx.send(
                f"{ctx.author.mention} You did not send a replay file. Aborting."
            )
            return

        today = date.today()
        today = today.strftime("%b-%d-%Y")

        await csv_message.attachments[0].save(
            f"CSV_Files/{csv_message.author.id}_{today}_attendee_list.csv"
        )

        file_location = f"CSV_Files/{csv_message.author.id}_{today}_attendee_list.csv"

        players = f.parse_csv(file_location)
        players = await f.scrape_web(players)
        players = f.sort(players)
        players = f.average(players)
        f.output(players)
        with open("Seeded.csv", "rb") as fp:
            await ctx.send(file=discord.File(fp, "Seeded.csv"))
        await ctx.send(f"{ctx.author.mention}")

        return


def setup(bot):
    bot.add_cog(Seeder(bot))

