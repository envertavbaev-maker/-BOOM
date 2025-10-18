# Telegram Crypto Pump Alert Bot

## Overview

This is a Telegram bot that monitors cryptocurrency price movements on Binance and sends automated alerts to a Telegram channel when significant price increases (pumps) are detected. The bot continuously polls the Binance API for top price gainers and notifies subscribers about potential trading opportunities.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Type
Single-file Python script designed to run as a long-running service/daemon. The architecture is intentionally minimal and straightforward for ease of deployment on platforms like Replit.

### Core Components

**Monitoring Loop**
- The bot runs continuously, checking cryptocurrency prices at configurable intervals (default: 5 minutes)
- Uses synchronous HTTP requests to fetch market data from Binance public API
- Implements a time-based polling strategy rather than webhook-based updates

**Signal Detection Logic**
- Filters cryptocurrencies based on 24-hour percentage price change
- Configurable threshold for what constitutes a "pump" (default: 15% gain)
- Focuses on top 20 gainers to reduce noise and focus on significant movements

**Message Formatting**
- Structures alerts with emoji indicators for visual clarity
- Includes key metrics: symbol, percentage gain, current price, trading volume
- Provides direct TradingView links for further analysis
- Uses Telegram's Markdown formatting for emphasis

### Technology Stack

**Runtime Environment**
- Python 3.x as the primary runtime
- Designed for continuous execution (24/7 monitoring)

**Key Libraries**
- `python-telegram-bot`: Handles Telegram Bot API communication
- `requests`: HTTP client for Binance API calls
- `asyncio`: Async support for non-blocking Telegram message sending

**Configuration Management**
- Environment variables for all configurable parameters
- Zero hardcoded credentials (security best practice)
- Fallback defaults for optional settings

### Error Handling Strategy

**Graceful Degradation**
- HTTP request failures are caught and logged without stopping the bot
- Message sending errors are isolated per-signal to prevent cascade failures
- Missing environment variables cause immediate startup failure with clear error messages

**Rationale**: The bot prioritizes availability over perfect accuracy. It's better to skip one data fetch cycle than to crash entirely.

## External Dependencies

### Binance API
- **Endpoint**: `https://api.binance.com/api/v3/ticker/24hr`
- **Purpose**: Fetches 24-hour price statistics for all trading pairs
- **Authentication**: None required (public endpoint)
- **Rate Limits**: Not explicitly handled; relies on conservative polling interval
- **Data Format**: JSON array of ticker objects with price, volume, and percentage change

### Telegram Bot API
- **Purpose**: Sends formatted messages to a specified channel
- **Authentication**: Bot token via environment variable `TELEGRAM_BOT_TOKEN`
- **Message Format**: Markdown-formatted text messages
- **Channel Access**: Requires bot to be added as admin to target channel

### Environment Variables
Required:
- `TELEGRAM_BOT_TOKEN`: Bot authentication token from BotFather

Optional:
- `TELEGRAM_CHANNEL_ID`: Target channel username/ID (default: @boom_crypto_boom)
- `PUMP_THRESHOLD`: Minimum percentage gain to trigger alert (default: 15.0)
- `CHECK_INTERVAL`: Seconds between API checks (default: 300)

### External Links
- TradingView: Used for chart links in alert messages (no API integration)