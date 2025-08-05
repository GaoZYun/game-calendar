# 🎮 Game Release Calendar Subscription Service

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Supported-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-green.svg)](https://www.python.org/)

An automated game release calendar service based on GameSky data, supporting iCal subscription format for integration with various calendar applications.

English | [中文](README.md)

## 📸 Preview

![Service Interface Preview](https://via.placeholder.com/800x400?text=Game+Release+Calendar+Service+Interface)

> Note: Actual screenshots will be added after deployment

## ✨ Features

- 🔄 **Auto Update**: Daily automatic crawling of latest game release information
- 📅 **iCal Subscription**: Standard calendar format supporting all mainstream calendar apps
- 🎯 **Multiple Subscriptions**: Complete calendar and upcoming games (within 30 days) options
- 🌐 **Web Interface**: User-friendly management and preview interface
- 🐳 **Docker Deployment**: One-click deployment, ready to use
- 📱 **Responsive Design**: Support for mobile and desktop access

## 🚀 Quick Start

### Docker Deployment (Recommended)

1. **Clone the project**
```bash
git clone https://github.com/your-username/game-calendar.git
cd game-calendar
```

2. **One-click deployment**
```bash
# Development environment
./deploy.sh

# Production environment (with Nginx)
./deploy.sh --prod

# Rebuild and deploy
./deploy.sh --build
```

3. **Access the service**
- Homepage: http://localhost:9000
- Complete calendar: http://localhost:9000/calendar.ics
- Upcoming games: http://localhost:9000/upcoming.ics

### Manual Deployment

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Start service**
```bash
cd src
python web_server.py
```

## 📱 How to Use Calendar Subscription

### iPhone/iPad
1. Settings → Calendar → Accounts → Add Account → Other
2. Select "Add Subscribed Calendar"
3. Enter subscription URL: `http://your-domain:9000/calendar.ics`

### Google Calendar
1. Open Google Calendar
2. Click "+" next to "Other calendars"
3. Select "From URL"
4. Paste subscription URL

### Outlook
1. File → Account Settings → Internet Calendars
2. Click "New"
3. Enter subscription URL

### macOS Calendar
1. File → New Calendar Subscription
2. Enter subscription URL

## 🔧 Configuration

### Environment Variables
- `TZ`: Timezone setting (default: Asia/Shanghai)
- `PYTHONUNBUFFERED`: Python output buffering (default: 1)

### Data Storage
- Game data saved in `data/games_data.json`
- Log files saved in `logs/` directory
- Data automatically updates every 24 hours

## 📋 API Documentation

### Get Game List
```
GET /api/games?days=30
```

### Get Service Status
```
GET /api/status
```

### Manual Data Update
```
POST /api/update
```

## 🛠️ Development

### Project Structure
```
game-calendar/
├── src/
│   ├── game_scraper.py     # Web crawler
│   ├── ical_generator.py   # iCal generator
│   └── web_server.py       # Web service
├── templates/
│   └── index.html          # Frontend page
├── docker-compose.yml      # Docker orchestration
├── Dockerfile             # Docker image
├── requirements.txt       # Python dependencies
└── deploy.sh             # Deployment script
```

### Custom Crawler Rules
Edit selectors and parsing rules in `src/game_scraper.py`:
- `extract_game_info()`: Modify game information extraction logic
- `parse_date()`: Adjust date parsing rules
- `get_monthly_urls()`: Change URL generation rules

### Custom Calendar Format
Edit `src/ical_generator.py`:
- `create_game_event()`: Modify event creation logic
- Adjust event titles, descriptions, categories, etc.

## 📊 Monitoring and Maintenance

### View Logs
```bash
# View all logs
docker-compose logs

# Real-time log viewing
docker-compose logs -f

# View specific service logs
docker-compose logs game-calendar
```

### Manual Data Update
```bash
curl -X POST http://localhost:9000/api/update
```

### Restart Service
```bash
docker-compose restart
```

## 🔒 Production Environment Recommendations

1. **Use HTTPS**: Configure SSL certificates
2. **Set Domain**: Modify `server_name` in `nginx.conf`
3. **Restrict Access**: Add firewall rules
4. **Regular Backup**: Backup `data/` directory
5. **Monitor Service**: Use health checks to monitor service status

## ⚠️ Important Notes

- This project is for personal learning and use only
- Please comply with the target website's robots.txt and terms of use
- Crawler frequency is limited to avoid pressure on target websites
- Data accuracy depends on source websites and may have delays or errors

## 🐛 Troubleshooting

### Service Won't Start
1. Check if port is occupied: `netstat -an | grep 9000`
2. View container logs: `docker-compose logs`
3. Check Docker and Docker Compose versions

### Data Update Failed
1. Check network connection
2. View crawler logs
3. Verify target website accessibility

### Calendar Subscription Cannot Be Added
1. Confirm subscription URL is accessible
2. Check firewall settings
3. Verify iCal format is correct

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) first.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

**Data Source:** [GameSky](https://ku.gamersky.com)  
**Last Updated:** August 2025