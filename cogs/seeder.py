import discord
from discord.ext import commands
import config
import asyncio


async def is_seeder(ctx):
    for role in ctx.author.roles:
        if role.id == config.seeder_role:
            return True
    return False


class SeederCog(commands.Cog, name="SeederCog"):
    def __init__(self, bot):
        self.bot = bot

    @commands.check(is_seeder)
    @commands.command()
    async def seed(self, ctx, csv_file):
        """This command accepts a csv file to use for the seeding process"""

        return  # csv file here

