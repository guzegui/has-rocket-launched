
# When Did the Rocket Launch?

A simple **Telegram bot** that helps you find the exact frame of a rocket launch using a binary search algorithm. 

Built with [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) and designed for clean modular structure and easy containerization.

---

## Overview

This bot connects to an external FrameX API to process video frame data and determine the rocket’s launch time.  

It responds to Telegram commands using long polling (no webhooks needed).

Once deployed, the bot will run the program via the command /start

---

## Tech Stack

- **Python 3.12**
- **python-telegram-bot 21.x**
- **httpx** for async HTTP requests
- **Docker** for deployment

---

## Project Structure

```

has-rocket-launched/
├── Dockerfile              # Container definition
├── pyproject.toml          # Project metadata
├── requirements.txt        # Dependencies list
└── src/
└── rocketbot/
├── app.py          # Main bot logic
├── clients/        # API clients (FrameX)
├── handlers/       # Telegram command & callback handlers
├── services/       # Business logic modules
└── utils/          # Logging and helper functions

````

---

## Run Locally (with Python)

### 1. Install dependencies
Create a virtual environment (optional but recommended):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
````

### 2. Configure environment

Create a `.env` file in the project root with your settings:

```bash
BOT_TOKEN=your_telegram_bot_token
API_BASE=https://your-framex-api-base
```
| Variable    | Description                                                  |
| ----------- | ------------------------------------------------------------ |
| `BOT_TOKEN` | Telegram bot token from [@BotFather](https://t.me/BotFather) |
| `API_BASE`  | Base URL of the FrameX API endpoint                          |

### 3. Start the bot

```bash
python -m rocketbot
```

You should see logs like:

```
INFO | rocketbot.app | Bot starting with long polling...
```

---

## Run with Docker

It can also run as a docker container, which you can then run as a service (ex. systemd) from any machine.

### 1. Build the image

```bash
docker build -t rocketbot:latest .
```

### 2. Run the container

```bash
docker run --rm --env-file .env rocketbot:latest
```
---

## Development Notes

* The entry point is `rocketbot/__main__.py`, so the bot can run via:

  ```bash
  python -m rocketbot
  ```
* Long polling means no extra server or port configuration is needed.
* To rebuild and rerun in Docker:

  ```bash
  docker build -t rocketbot:latest .
  docker run --rm --env-file .env rocketbot:latest
  ```

---

## License

GPLv3 License © 2025 [@guzegui](https://github.com/guzegui)
