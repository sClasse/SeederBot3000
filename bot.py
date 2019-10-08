# TODO Add multiple roles/channels to config file
# TODO Add printing each guild the bot is in and remove all roles printing.
import discord
from discord.ext import commands

import config
import asyncio


# Define the cogs to be loaded at bot startup.
initial_cogs = ["cogs.seeder", "cogs.owner"]

if __name__ in "__main__":
    bot = commands.Bot(
        command_prefix="?", description="Seeder Bot 3000. Created by Classé"
    )

    # Remove default help command.
    bot.remove_command("help")

    for cog in initial_cogs:
        try:
            bot.load_extension(cog)
        except Exception as e:
            print(f"can't load extension: {cog}.")

    @bot.event
    async def on_ready():
        game = discord.Game(name="Sowing Seeds")
        await bot.change_presence(status=discord.Status.online, activity=game)
        print("Bot online!")
        print(f"Name: {bot.user.name}")
        print(f"ID: {bot.user.id}")
        print(" ".join([f"{f.name}: {f.id}," for f in bot.guilds[0].roles]))
        print(" ".join([c.name for c in bot.commands]))

    @bot.event
    async def on_command_error(ctx, error):
        print(error)
        if isinstance(error, commands.errors.CommandOnCooldown) or isinstance(
            error, commands.errors.CommandNotFound
        ):
            await ctx.send(f"{ctx.author.mention} {error}")
        else:
            channel = discord.utils.get(ctx.guild.channels, id=config.errors_channel)
            await channel.send(
                f"An error was raised within the {ctx.command.name} command.\nThis command was used by {ctx.author.display_name}.\n{error}"
            )

    bot.run(config.bot_token, bot=True, reconnect=True)
