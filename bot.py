import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import datetime

load_dotenv()

def _getenv_int(name, default=0):
    val = os.getenv(name)
    try:
        return int(val) if val not in (None, '', 'None') else default
    except (TypeError, ValueError):
        return default

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Configuration
WELCOME_CHANNEL_ID = _getenv_int('WELCOME_CHANNEL_ID', 0)
LOGS_CHANNEL_ID = _getenv_int('LOGS_CHANNEL_ID', 0)
TICKET_CATEGORY_ID = _getenv_int('TICKET_CATEGORY_ID', 0)
TICKET_REQUEST_CHANNEL_ID = _getenv_int('TICKET_REQUEST_CHANNEL_ID', 0)
AUTO_ROLE_ID = _getenv_int('AUTO_ROLE_ID', 0)

# Ticket storage
tickets = {}

async def log_action(guild, message, color=0x00ff00):
    """Log actions to the logs channel"""
    if LOGS_CHANNEL_ID:
        logs_channel = guild.get_channel(LOGS_CHANNEL_ID)
        if logs_channel:
            embed = discord.Embed(
                description=message,
                color=color,
                timestamp=datetime.datetime.now()
            )
            await logs_channel.send(embed=embed)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching,
        name="BlockForge Studios"
    ))
    
    # Debug: Print all commands in the tree
    print(f"Commands in tree: {len(bot.tree.get_commands())}")
    for cmd in bot.tree.get_commands():
        print(f"  - {cmd.name}: {cmd.description}")
    
    try:
        for guild in bot.guilds:
            synced = await bot.tree.sync(guild=guild)
            print(f"Synced {len(synced)} command(s) for guild {guild.name}")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.event
async def on_member_join(member):
    # Welcome system with auto-role
    welcome_channel = member.guild.get_channel(WELCOME_CHANNEL_ID) if WELCOME_CHANNEL_ID else member.guild.system_channel
    
    if welcome_channel:
        welcome_message = f"""🎉 Welcome {member.mention} to **BlockForge Studios!**

You are member #{member.guild.member_count}.

📜 Read the rules
🎭 Pick your roles
💬 Introduce yourself in #general

We hope you enjoy your stay! ⚒️"""
        
        await welcome_channel.send(welcome_message)
    
    # Auto-role assignment
    if AUTO_ROLE_ID:
        role = member.guild.get_role(AUTO_ROLE_ID)
        if role:
            await member.add_roles(role)
    
    # Log the join
    await log_action(member.guild, f"📥 **{member}** joined the server", color=0x00ff00)

@bot.event
async def on_member_remove(member):
    # Log the leave
    await log_action(member.guild, f"📤 **{member}** left the server", color=0xff0000)

@bot.event
async def on_message_delete(message):
    # Log message deletions (ignore bot messages)
    if not message.author.bot:
        await log_action(message.guild, f"🗑️ Message by **{message.author}** deleted in **{message.channel.name}**: `{message.content}`", color=0xffaa00)

@bot.event
async def on_message_edit(before, after):
    # Log message edits (ignore bot messages)
    if not before.author.bot and before.content != after.content:
        await log_action(before.guild, f"✏️ Message edited by **{before.author}** in **{before.channel.name}**", color=0xffaa00)

@bot.command(name='ping')
async def ping(ctx):
    await ctx.send(f'Pong! 🏓 Latency: {round(bot.latency * 1000)}ms')

@bot.command(name='info')
async def info(ctx):
    embed = discord.Embed(
        title="BlockForge Studios Bot",
        description="Official Discord bot for BlockForge Studios",
        color=0x00ff00
    )
    embed.add_field(name="Prefix", value="!", inline=True)
    embed.add_field(name="Servers", value=str(len(bot.guilds)), inline=True)
    embed.add_field(name="Members", value=str(len(set(bot.get_all_members()))), inline=True)
    embed.set_footer(text="BlockForge Studios © 2024")
    await ctx.send(embed=embed)

@bot.command(name='announce')
@commands.has_permissions(administrator=True)
async def announce(ctx, *, message):
    embed = discord.Embed(
        title="📢 Official Announcement",
        description=message,
        color=0xff0000
    )
    embed.set_footer(text=f"Posted by {ctx.author}")
    await ctx.send(embed=embed)

@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 10):
    await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f'Cleared {amount} messages', delete_after=3)
    await log_action(ctx.guild, f"🧹 **{ctx.author}** cleared {amount} messages in **{ctx.channel.name}**", color=0xffaa00)

# Ticket System
@bot.event
async def on_message(message):
    """Auto-create ticket when message is sent in ticket request channel"""
    if message.author.bot:
        return
    
    # Process commands first
    await bot.process_commands(message)
    
    # Check if message is in ticket request channel
    if TICKET_REQUEST_CHANNEL_ID and message.channel.id == TICKET_REQUEST_CHANNEL_ID:
        # Check if user already has an open ticket
        for channel in message.guild.channels:
            if channel.name.startswith(f"ticket-{message.author.id}-"):
                await message.channel.send(f"{message.author.mention} You already have an open ticket!", delete_after=5)
                await message.delete()
                return
        
        if TICKET_CATEGORY_ID:
            category = message.guild.get_category(TICKET_CATEGORY_ID)
            if not category:
                await message.channel.send("Ticket category not found! Please configure TICKET_CATEGORY_ID", delete_after=5)
                await message.delete()
                return
        else:
            category = None
        
        ticket_number = len(tickets) + 1
        channel_name = f"ticket-{message.author.id}-{ticket_number}"
        
        overwrites = {
            message.guild.default_role: discord.PermissionOverwrite(read_messages=False),
            message.author: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            message.guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        
        channel = await message.guild.create_text_channel(
            name=channel_name,
            category=category,
            overwrites=overwrites
        )
        
        tickets[channel.id] = {
            "user": message.author.id,
            "number": ticket_number,
            "reason": message.content
        }
        
        embed = discord.Embed(
            title=f"🎫 Ticket #{ticket_number}",
            description=f"Support ticket created by {message.author.mention}\n\n**Reason:** {message.content}",
            color=0x00ff00
        )
        embed.add_field(name="Commands", value="!close - Close the ticket\n!add @user - Add user to ticket", inline=False)
        await channel.send(embed=embed)
        await message.channel.send(f"{message.author.mention} Ticket created! Go to {channel.mention}", delete_after=5)
        await message.delete()
        
        await log_action(message.guild, f"🎫 **{message.author}** created ticket #{ticket_number}: {message.content}", color=0x00ff00)

@bot.command(name='close')
async def close(ctx):
    """Close the current ticket"""
    if ctx.channel.name.startswith("ticket-"):
        ticket_info = tickets.get(ctx.channel.id)
        if ticket_info:
            user = ctx.guild.get_member(ticket_info["user"])
            embed = discord.Embed(
                title="🎫 Ticket Closed",
                description=f"Ticket #{ticket_info['number']} has been closed",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            await log_action(ctx.guild, f"🎫 **{ctx.author}** closed ticket #{ticket_info['number']}", color=0xff0000)
            del tickets[ctx.channel.id]
            await ctx.channel.delete()
        else:
            await ctx.send("This ticket is not in the database!")
    else:
        await ctx.send("This is not a ticket channel!")

@bot.command(name='add')
async def add(ctx, member: discord.Member):
    """Add a user to the ticket"""
    if ctx.channel.name.startswith("ticket-"):
        await ctx.channel.set_permissions(member, read_messages=True, send_messages=True)
        await ctx.send(f"Added {member.mention} to the ticket")
        await log_action(ctx.guild, f"➕ **{ctx.author}** added **{member}** to ticket", color=0x00ff00)
    else:
        await ctx.send("This is not a ticket channel!")

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to use this command! ❌")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Missing required argument! ❌")
    else:
        print(f'Error: {error}')

# Setup slash commands
@bot.tree.command(name="ping", description="Test command")
async def ping_slash(interaction: discord.Interaction):
    await interaction.response.send_message(f"Pong! 🏓 Latency: {round(bot.latency * 1000)}ms", ephemeral=True)

@bot.tree.command(name="info", description="Get bot information")
async def info_slash(interaction: discord.Interaction):
    embed = discord.Embed(
        title="BlockForge Studios Bot",
        description="Official Discord bot for BlockForge Studios",
        color=0x00ff00
    )
    embed.add_field(name="Prefix", value="!", inline=True)
    embed.add_field(name="Servers", value=str(len(bot.guilds)), inline=True)
    embed.add_field(name="Members", value=str(len(set(bot.get_all_members()))), inline=True)
    embed.set_footer(text="BlockForge Studios © 2024")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="userinfo", description="Get information about a user")
@app_commands.describe(user="The user to get info about")
async def userinfo_slash(interaction: discord.Interaction, user: discord.Member):
    embed = discord.Embed(
        title=f"User Info: {user.name}",
        color=0x00ff00
    )
    embed.add_field(name="ID", value=user.id, inline=True)
    embed.add_field(name="Joined", value=user.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Created", value=user.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Roles", value=", ".join([role.name for role in user.roles[1:]]), inline=False)
    embed.set_thumbnail(url=user.avatar.url if user.avatar else None)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="serverinfo", description="Get server information")
async def serverinfo_slash(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(
        title=f"Server Info: {guild.name}",
        color=0x00ff00
    )
    embed.add_field(name="ID", value=guild.id, inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Owner", value=guild.owner.name, inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="kick", description="Kick a user")
@app_commands.describe(user="The user to kick", reason="The reason for kicking")
@app_commands.checks.has_permissions(kick_members=True)
async def kick_slash(interaction: discord.Interaction, user: discord.Member, reason: str = "No reason provided"):
    await user.kick(reason=reason)
    await interaction.response.send_message(f"👢 Kicked {user.mention} for: {reason}", ephemeral=True)
    await log_action(interaction.guild, f"👢 **{interaction.user}** kicked **{user}** for: {reason}", color=0xff0000)

@bot.tree.command(name="ban", description="Ban a user")
@app_commands.describe(user="The user to ban", reason="The reason for banning")
@app_commands.checks.has_permissions(ban_members=True)
async def ban_slash(interaction: discord.Interaction, user: discord.Member, reason: str = "No reason provided"):
    await user.ban(reason=reason)
    await interaction.response.send_message(f"🔨 Banned {user.mention} for: {reason}", ephemeral=True)
    await log_action(interaction.guild, f"🔨 **{interaction.user}** banned **{user}** for: {reason}", color=0xff0000)

@bot.tree.command(name="setup", description="Configure bot settings")
@app_commands.describe(
    welcome_channel="Welcome channel for new members",
    logs_channel="Channel for bot logs",
    ticket_category="Category for ticket channels",
    ticket_request="Channel where users send messages to create tickets",
    auto_role="Role to auto-assign to new members"
)
@app_commands.checks.has_permissions(administrator=True)
async def setup(
    interaction: discord.Interaction,
    welcome_channel: discord.TextChannel = None,
    logs_channel: discord.TextChannel = None,
    ticket_category: discord.CategoryChannel = None,
    ticket_request: discord.TextChannel = None,
    auto_role: discord.Role = None
):
    global WELCOME_CHANNEL_ID, LOGS_CHANNEL_ID, TICKET_CATEGORY_ID, TICKET_REQUEST_CHANNEL_ID, AUTO_ROLE_ID
    
    changes = []
    
    if welcome_channel:
        WELCOME_CHANNEL_ID = welcome_channel.id
        changes.append(f"Welcome Channel → {welcome_channel.mention}")
    
    if logs_channel:
        LOGS_CHANNEL_ID = logs_channel.id
        changes.append(f"Logs Channel → {logs_channel.mention}")
    
    if ticket_category:
        TICKET_CATEGORY_ID = ticket_category.id
        changes.append(f"Ticket Category → {ticket_category.name}")
    
    if ticket_request:
        TICKET_REQUEST_CHANNEL_ID = ticket_request.id
        changes.append(f"Ticket Request Channel → {ticket_request.mention}")
    
    if auto_role:
        AUTO_ROLE_ID = auto_role.id
        changes.append(f"Auto Role → {auto_role.mention}")
    
    if changes:
        await interaction.response.send_message(f"✅ Updated settings:\n" + "\n".join(f"• {c}" for c in changes), ephemeral=True)
    else:
        await interaction.response.send_message("❌ No settings were changed. Please select at least one option.", ephemeral=True)

if __name__ == '__main__':
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("Error: DISCORD_TOKEN not found in environment variables")
    else:
        bot.run(token)
