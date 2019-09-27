import discord
from discord.ext import commands
import config


def get_prefix(bot, message):
    prefixes = ["?"]
    # If the message was not in a guild, AKA if someone PM'd the bot.

    return commands.when_mentioned_or(*prefixes)(bot, message)
