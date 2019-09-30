import discord
from discord.ext import commands

import config
import asyncio
import functions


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
    async def seed(self, ctx, csv_file):
        """This command accepts a csv file to use for the seeding process"""

        await ctx.send("Please send the attendee csv file.")

        def check_attachment(m):
            return m.author.id == ctx.author.id and m.channel.id == ctx.channel.id

        try:
            await_message = await self.bot.wait_for(
                "message", check=check_attachment, timeout=120.0
            )
        except asyncio.TimeoutError:
            await ctx.send(
                f"{ctx.author.mention} Took too long. Please use the command again."
            )
            return

        if not await_message.attachments:
            await ctx.send(
                f"{ctx.author.mention} You didn't send an attachment. Aborting."
            )
            return

       scrape_web(parse_csv(csv_file))

        return  # csv file here


def setup(bot):
    bot.add_cog(Seeder(bot))

