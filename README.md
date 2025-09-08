# Telegram Multi-Purpose Assistant Bot

A comprehensive Telegram bot built with Python and the `python-telegram-bot` library. This bot serves as a multi-purpose assistant with **55+ commands** covering productivity, entertainment, utilities, finance, health, and more.

## Features

- **Async Operations**: High-performance async handling for smooth user experience
- **Database Persistence**: SQLite database for storing user data (expenses, workouts, todos, etc.)
- **Interactive Elements**: Inline keyboards, reply keyboards, polls, and media handling
- **Games & Entertainment**: Number guessing game, quizzes, jokes, quotes, facts, motivational messages
- **Productivity Tools**: Todo lists, reminders, habit tracking, event scheduling, code snippets
- **Utilities**: Calculator, translator, unit converter, password generator, QR codes, math solver
- **Information Services**: Weather, news, timezone, dictionary, word definitions
- **Finance & Health**: Expense tracking, workout logging, recipe suggestions
- **Code Management**: Code snippet storage and retrieval
- **Admin Features**: Broadcasting, command management, chat administration
- **Smart Keyboards**: Both inline and reply keyboards with all features accessible via buttons

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- A Telegram Bot Token (get one from [@BotFather](https://t.me/botfather))

### Installation

1. **Clone or download the repository**

   ```bash
   cd /path/to/your/workspace
   ```

2. **Install dependencies**

   ```bash
   pip install python-telegram-bot aiohttp python-dotenv
   ```

3. **Create environment file**
   Create a `.env` file in the same directory as the bot script:

   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ```

4. **Run the bot**

   ```bash
   python TelegramAvailableMethodsAsync.py
   ```

The bot will automatically create a SQLite database (`database.db`) on first run.

## Quick Start

1. Start a chat with your bot on Telegram
2. Send `/start` to see the welcome message and inline keyboard
3. Send `/keyboard` to get the reply keyboard with all buttons
4. Use `/help` to see all available commands
5. Use `/learn <command>` to get detailed help for any specific command

## Command Reference

### Core Commands

#### `/start`

- **Description**: Welcome message with interactive inline keyboard
- **Usage**: `/start`
- **What it does**: Displays a fun welcome message and inline keyboard for quick navigation to all features
- **Example**: `/start`

#### `/help`

- **Description**: Comprehensive command list organized by category
- **Usage**: `/help`
- **What it does**: Shows all available commands organized by category with brief descriptions
- **Example**: `/help`

#### `/learn <command>`

- **Description**: Detailed guide for any command with examples and user journey
- **Usage**: `/learn weather` (replace 'weather' with any command name)
- **What it does**: Provides step-by-step instructions, examples, and user journey guides for using specific commands
- **Example**: `/learn todo`

#### `/keyboard`

- **Description**: Show reply keyboard with all features
- **Usage**: `/keyboard`
- **What it does**: Displays a persistent reply keyboard with buttons for all bot features
- **Example**: `/keyboard`

### Media & Content Commands

#### `/photo`

- **Description**: Send test photo
- **Usage**: `/photo`
- **What it does**: Sends a sample photo file
- **Example**: `/photo`

#### `/audio`

- **Description**: Send test audio
- **Usage**: `/audio`
- **What it does**: Sends a sample audio file
- **Example**: `/audio`

#### `/document`

- **Description**: Send test document
- **Usage**: `/document`
- **What it does**: Sends a sample document file
- **Example**: `/document`

#### `/video`

- **Description**: Send test video
- **Usage**: `/video`
- **What it does**: Sends a sample video file
- **Example**: `/video`

#### `/animation`

- **Description**: Send test animation
- **Usage**: `/animation`
- **What it does**: Sends an animated GIF
- **Example**: `/animation`

#### `/voice`

- **Description**: Send test voice message
- **Usage**: `/voice`
- **What it does**: Sends a sample voice message
- **Example**: `/voice`

#### `/videonote`

- **Description**: Send test video note
- **Usage**: `/videonote`
- **What it does**: Sends a circular video note
- **Example**: `/videonote`

#### `/mediagroup`

- **Description**: Send media group
- **Usage**: `/mediagroup`
- **What it does**: Sends multiple media files as an album
- **Example**: `/mediagroup`

### Interactive Elements

#### `/poll`

- **Description**: Create test poll
- **Usage**: `/poll`
- **What it does**: Creates a sample poll for users to vote on
- **Example**: `/poll`

#### `/dice`

- **Description**: Roll animated dice
- **Usage**: `/dice`
- **What it does**: Sends an animated dice that rolls randomly
- **Example**: `/dice`

#### `/location`

- **Description**: Send test location
- **Usage**: `/location`
- **What it does**: Shares a sample location on the map
- **Example**: `/location`

#### `/venue`

- **Description**: Send test venue
- **Usage**: `/venue`
- **What it does**: Shares venue information with location
- **Example**: `/venue`

#### `/contact`

- **Description**: Send test contact
- **Usage**: `/contact`
- **What it does**: Shares a sample contact card
- **Example**: `/contact`

#### `/chataction`

- **Description**: Show typing indicator
- **Usage**: `/chataction`
- **What it does**: Demonstrates chat action (typing indicator)
- **Example**: `/chataction`

#### `/quiz`

- **Description**: Take a quiz
- **Usage**: `/quiz`
- **What it does**: Presents a random quiz question with multiple choice answers
- **Example**: `/quiz`

### Games & Entertainment

#### `/game`

- **Description**: Start number guessing game
- **Usage**: `/game`
- **What it does**: Starts a game where you guess a number between 1-100
- **Example**: `/game` then `/guess 50`

#### `/guess <number>`

- **Description**: Make a guess in the number game
- **Usage**: `/guess <number>`
- **What it does**: Guesses the number in the current game
- **Example**: `/guess 42`

#### `/stats`

- **Description**: View game statistics
- **Usage**: `/stats`
- **What it does**: Shows your games won and performance statistics
- **Example**: `/stats`

#### `/joke`

- **Description**: Get random joke
- **Usage**: `/joke`
- **What it does**: Shares a funny joke from a collection
- **Example**: `/joke`

#### `/quote`

- **Description**: Get inspirational quote
- **Usage**: `/quote`
- **What it does**: Shares a motivational quote from famous people
- **Example**: `/quote`

#### `/fact`

- **Description**: Get random fact
- **Usage**: `/fact`
- **What it does**: Shares an interesting fact
- **Example**: `/fact`

#### `/motivate`

- **Description**: Get motivational message
- **Usage**: `/motivate`
- **What it does**: Provides encouragement and motivation
- **Example**: `/motivate`

### Productivity Tools

#### `/todo add <task>`

- **Description**: Add todo item
- **Usage**: `/todo add <task>`
- **What it does**: Adds a new task to your todo list
- **Example**: `/todo add Buy groceries`

#### `/todo list`

- **Description**: List todos
- **Usage**: `/todo list`
- **What it does**: Shows all your current todos with completion status
- **Example**: `/todo list`

#### `/todo done <id>`

- **Description**: Mark todo as complete
- **Usage**: `/todo done <id>`
- **What it does**: Marks the specified todo as completed
- **Example**: `/todo done 1`

#### `/remind <time> <message>`

- **Description**: Set reminder
- **Usage**: `/remind <time> <message>` (time format: YYYY-MM-DDTHH:MM)
- **What it does**: Sets a reminder for the specified time
- **Example**: `/remind 2024-12-25T10:00 Doctor appointment`

#### `/reminders`

- **Description**: List reminders
- **Usage**: `/reminders`
- **What it does**: Shows all your set reminders
- **Example**: `/reminders`

#### `/event add <date> <event>`

- **Description**: Add event
- **Usage**: `/event add <date> <event>` (date format: YYYY-MM-DD)
- **What it does**: Schedules an event for the specified date
- **Example**: `/event add 2024-12-25 Christmas party`

#### `/event list`

- **Description**: List events
- **Usage**: `/event list`
- **What it does**: Shows all your scheduled events
- **Example**: `/event list`

#### `/habit add <habit>`

- **Description**: Add habit to track
- **Usage**: `/habit add <habit>`
- **What it does**: Adds a new habit for daily tracking
- **Example**: `/habit add Exercise daily`

#### `/habit check <habit>`

- **Description**: Check off habit
- **Usage**: `/habit check <habit>`
- **What it does**: Marks the habit as completed for today and tracks streaks
- **Example**: `/habit check Exercise daily`

#### `/habit stats`

- **Description**: View habit statistics
- **Usage**: `/habit stats`
- **What it does**: Shows your habit streaks and progress
- **Example**: `/habit stats`

### Finance & Health

#### `/addexpense <amount> <category>`

- **Description**: Add expense
- **Usage**: `/addexpense <amount> <category>`
- **What it does**: Logs an expense in your personal finance tracker
- **Example**: `/addexpense 25 groceries`

#### `/expenses`

- **Description**: View expenses
- **Usage**: `/expenses`
- **What it does**: Shows your expense history with timestamps
- **Example**: `/expenses`

#### `/workout <exercise> <reps>`

- **Description**: Log workout
- **Usage**: `/workout <exercise> <reps>`
- **What it does**: Records your exercise session
- **Example**: `/workout pushups 20`

#### `/workouts`

- **Description**: View workout history
- **Usage**: `/workouts`
- **What it does**: Shows your workout log with timestamps
- **Example**: `/workouts`

#### `/recipe <ingredient>`

- **Description**: Get recipe
- **Usage**: `/recipe <ingredient>`
- **What it does**: Provides a simple recipe based on the ingredient
- **Example**: `/recipe chicken`

### Utilities

#### `/calc <expression>`

- **Description**: Calculate expression
- **Usage**: `/calc <expression>`
- **What it does**: Evaluates mathematical expressions safely
- **Example**: `/calc 2 + 2 * 3`

#### `/convert <amount> <from> <to>`

- **Description**: Currency conversion
- **Usage**: `/convert <amount> <from> <to>`
- **What it does**: Converts between currencies using mock rates
- **Example**: `/convert 100 USD EUR`

#### `/unit <value> <from> <to>`

- **Description**: Unit conversion
- **Usage**: `/unit <value> <from> <to>`
- **What it does**: Converts between units (temperature, length, weight)
- **Example**: `/unit 100 celsius fahrenheit`

#### `/translate <text> <from> <to>`

- **Description**: Translate text
- **Usage**: `/translate <text> <from> <to>`
- **What it does**: Translates text between languages using mock translations
- **Example**: `/translate hello en es`

#### `/define <word>`

- **Description**: Get word definition
- **Usage**: `/define <word>`
- **What it does**: Provides dictionary definition of a word
- **Example**: `/define algorithm`

#### `/solve <equation>`

- **Description**: Solve math equation
- **Usage**: `/solve <equation>`
- **What it does**: Solves mathematical equations with mock solver
- **Example**: `/solve x^2 = 4`

#### `/password <length>`

- **Description**: Generate password
- **Usage**: `/password <length>` (default: 12, max: 50)
- **What it does**: Creates a secure random password
- **Example**: `/password 16`

#### `/qr <text>`

- **Description**: Generate QR code
- **Usage**: `/qr <text>`
- **What it does**: Creates a QR code for the given text/URL (mock implementation)
- **Example**: `/qr https://github.com`

#### `/weather <city>`

- **Description**: Get weather info
- **Usage**: `/weather <city>`
- **What it does**: Shows current weather for a city (mock data)
- **Example**: `/weather London`

#### `/news`

- **Description**: Get news headlines
- **Usage**: `/news`
- **What it does**: Shows latest news headlines (mock data)
- **Example**: `/news`

#### `/timezone <city>`

- **Description**: Get timezone info
- **Usage**: `/timezone <city>`
- **What it does**: Shows current time for a city
- **Example**: `/timezone Tokyo`

### Code Management

#### `/snippet save <name> <code>`

- **Description**: Save code snippet
- **Usage**: `/snippet save <name> <code>`
- **What it does**: Saves a code snippet for later retrieval
- **Example**: `/snippet save hello print('Hello World!')`

#### `/snippet get <name>`

- **Description**: Retrieve code snippet
- **Usage**: `/snippet get <name>`
- **What it does**: Retrieves a previously saved code snippet
- **Example**: `/snippet get hello`

### Admin Commands

#### `/admin`

- **Description**: Admin commands
- **Usage**: `/admin`
- **What it does**: Shows admin options (admin only)
- **Example**: `/admin`

#### `/broadcast <message>`

- **Description**: Broadcast message
- **Usage**: `/broadcast <message>`
- **What it does**: Sends message to all users (admin only)
- **Example**: `/broadcast Server maintenance tonight`

#### `/setcommands`

- **Description**: Set bot commands
- **Usage**: `/setcommands`
- **What it does**: Updates Telegram's command menu (admin only)
- **Example**: `/setcommands`

#### `/editmessage`

- **Description**: Demonstrate message editing
- **Usage**: `/editmessage`
- **What it does**: Shows how message editing works
- **Example**: `/editmessage`

#### `/deletemessage`

- **Description**: Demonstrate message deletion
- **Usage**: `/deletemessage`
- **What it does**: Shows how message deletion works
- **Example**: `/deletemessage`

#### `/echo <text>`

- **Description**: Echo text
- **Usage**: `/echo <text>`
- **What it does**: Repeats your message back
- **Example**: `/echo Hello World`

#### `/getchat`

- **Description**: Get chat information
- **Usage**: `/getchat`
- **What it does**: Shows information about the current chat
- **Example**: `/getchat`

#### `/getme`

- **Description**: Get bot information
- **Usage**: `/getme`
- **What it does**: Shows information about the bot
- **Example**: `/getme`

## Database Schema

The bot uses SQLite with the following tables for data persistence:

- **`users`**: User statistics and game data
  - `user_id` (PRIMARY KEY)
  - `games_won` (default: 0)

- **`game_state`**: Current game sessions
  - `user_id` (PRIMARY KEY)
  - `game_number`
  - `attempts` (default: 0)

- **`expenses`**: Financial expense tracking
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `amount` (REAL)
  - `category` (TEXT)
  - `date` (TEXT, default: CURRENT_TIMESTAMP)

- **`workouts`**: Fitness activity logging
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `exercise` (TEXT)
  - `reps` (INTEGER)
  - `date` (TEXT, default: CURRENT_TIMESTAMP)

- **`reminders`**: Scheduled reminders
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `message` (TEXT)
  - `remind_time` (TEXT)
  - `created_at` (TEXT, default: CURRENT_TIMESTAMP)

- **`todos`**: Task management
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `task` (TEXT)
  - `completed` (INTEGER, default: 0)
  - `created_at` (TEXT, default: CURRENT_TIMESTAMP)

- **`snippets`**: Code snippet storage
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `name` (TEXT)
  - `code` (TEXT)
  - `created_at` (TEXT, default: CURRENT_TIMESTAMP)

- **`events`**: Event scheduling
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `event_date` (TEXT)
  - `event_text` (TEXT)
  - `created_at` (TEXT, default: CURRENT_TIMESTAMP)

- **`habits`**: Habit tracking with streaks
  - `id` (PRIMARY KEY, AUTOINCREMENT)
  - `user_id`
  - `habit_name` (TEXT)
  - `streak` (INTEGER, default: 0)
  - `last_checked` (TEXT)
  - `created_at` (TEXT, default: CURRENT_TIMESTAMP)

## Architecture

### Class Structure

- **`TelegramBotAPI`**: Async wrapper for Telegram Bot API methods
  - Handles all API calls with retry logic and rate limiting
  - Provides clean interface for bot operations

- **`TelegramBotApp`**: Main application class
  - Manages handlers, database operations, and user interactions
  - Contains all command handlers and business logic
  - Handles both inline and reply keyboard interactions

### Key Features

- **Async/Await**: Full async implementation for high performance
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Database Layer**: SQLite with proper connection management
- **Modular Design**: Clean separation of concerns
- **Interactive UI**: Both inline and reply keyboards for better UX
- **Persistent Storage**: All user data stored in SQLite database
- **Admin System**: Built-in admin commands for bot management

## Notes

- **Mock Data**: Some features (weather, news, translations, currency conversion) currently use mock data for demonstration. For production use, integrate with real APIs.
- **Security**: Password generation uses cryptographically secure random generation.
- **Performance**: Async operations ensure smooth user experience even with multiple concurrent users.
- **Data Privacy**: All user data is stored locally in the SQLite database.
- **Keyboard Support**: Both inline keyboards (shown on `/start`) and reply keyboards (shown on `/keyboard`) provide full access to all features.
- **Error Handling**: The bot handles errors gracefully and provides user-friendly messages.
- **Scalability**: Modular design allows easy addition of new features.

## API Integration Ready

The bot is designed to easily integrate with real APIs:

- **Weather API**: Replace mock data in `weather_handler`
- **News API**: Replace mock data in `news_handler`
- **Translation API**: Replace mock translations in `translate_handler`
- **Currency API**: Replace mock rates in `convert_handler`
- **Dictionary API**: Replace mock definitions in `define_handler`

## Contributing

Feel free to contribute by:

- Adding new features and commands
- Improving existing functionality
- Fixing bugs and issues
- Enhancing documentation
- Adding real API integrations
- Improving UI/UX

## License

This project is open-source. Please check the license file for details.

## Support

For support or questions:

- Use `/help` for command reference
- Use `/learn <command>` for detailed guides
- Check the database logs for debugging
- Review the code comments for implementation details

---

**Last Updated**: September 2025
**Bot Version**: 2.0 - Multi-Purpose Assistant
**Total Commands**: 55+
**Database Tables**: 9
**Languages**: Python 3.8+
