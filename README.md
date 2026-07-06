# BlockForge Studios Discord Bot

Official Discord bot for BlockForge Studios game studio.

## Features

- **Welcome System**: 
  - Custom welcome messages with embeds
  - Auto-role assignment for new members
  - Member count and server info in welcome
- **Ticket System**:
  - Create support tickets with `!ticket [reason]`
  - Close tickets with `!close`
  - Add users to tickets with `!add @user`
  - Private ticket channels
- **Logging System**:
  - Member joins/leaves
  - Message deletions
  - Message edits
  - Ticket operations
  - Command usage
- **Announcements**: Admin-only announcement system with embeds
- **Moderation**: Message clearing commands
- **Info Command**: Displays bot and server statistics
- **Ping Command**: Check bot latency
- **Custom Presence**: Shows "Watching BlockForge Studios"

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   - Copy `.env.example` to `.env`
   - Add your Discord bot token and channel IDs:
     ```
     DISCORD_TOKEN=your_actual_token_here
     GUILD_ID=your_server_id_here
     WELCOME_CHANNEL_ID=your_welcome_channel_id_here
     LOGS_CHANNEL_ID=your_logs_channel_id_here
     TICKET_CATEGORY_ID=your_ticket_category_id_here
     AUTO_ROLE_ID=your_auto_role_id_here
     ```
   - To get channel IDs, enable Developer Mode in Discord (User Settings > Advanced), then right-click the channel and select "Copy ID"

3. **Create a Discord Bot**
   - Go to https://discord.com/developers/applications
   - Create a new application
   - Go to the "Bot" section and create a bot
   - Enable the following intents:
     - Message Content Intent
     - Server Members Intent
     - Presence Intent
   - Copy the bot token and add it to your `.env` file
   - Go to "OAuth2 > URL Generator"
   - Select scopes: `bot`
   - Select permissions: `Administrator` (or specific permissions you need)
   - Use the generated URL to invite the bot to your server

4. **Run the Bot**
   ```bash
   python bot.py
   ```

## Commands

| Command | Description | Permissions |
|---------|-------------|-------------|
| `!ping` | Check bot latency | None |
| `!info` | Display bot and server info | None |
| `!ticket [reason]` | Create a support ticket | None |
| `!close` | Close the current ticket | None |
| `!add @user` | Add user to ticket | None |
| `!announce <message>` | Send official announcement | Administrator |
| `!clear [amount]` | Clear messages (default: 10) | Manage Messages |

## Project Structure

```
blockforge-discord-bot/
├── bot.py              # Main bot file
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── .env                # Your actual environment variables (not in git)
└── README.md          # This file
```

## Customization

You can add more commands and features by editing `bot.py`. The bot uses `discord.py` library.

## Support

For issues or questions, contact the BlockForge Studios team.
