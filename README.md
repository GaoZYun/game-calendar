# 🎮 游戏发售日历订阅服务

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Supported-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-green.svg)](https://www.python.org/)

基于游民星空数据的自动化游戏发售日历，支持iCal订阅格式，可集成到各种日历应用中。

[English](README_EN.md) | 中文

## 📸 预览

![服务界面预览](https://via.placeholder.com/800x400?text=游戏发售日历服务界面)

> 注：实际截图需要在部署后添加

## ✨ 功能特性

- 🔄 **自动更新**：每日自动抓取最新游戏发售信息
- 📅 **iCal订阅**：标准日历格式，支持所有主流日历应用
- 🎯 **多种订阅**：完整日历和近期游戏（30天内）两种选择
- 🌐 **Web界面**：友好的管理和预览界面
- 🐳 **Docker部署**：一键部署，开箱即用
- 📱 **响应式设计**：支持手机和桌面访问

## 🚀 快速开始

### 使用Docker部署（推荐）

1. **克隆项目**
```bash
git clone <项目地址>
cd game-calendar
```

2. **一键部署**
```bash
# 开发环境部署
./deploy.sh

# 生产环境部署（包含Nginx）
./deploy.sh --prod

# 重新构建并部署
./deploy.sh --build
```

3. **访问服务**
- 主页：http://localhost:5000
- 完整日历：http://localhost:5000/calendar.ics
- 近期游戏：http://localhost:5000/upcoming.ics

### 手动部署

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **启动服务**
```bash
cd src
python web_server.py
```

## 📱 如何使用日历订阅

### iPhone/iPad
1. 设置 → 日历 → 账户 → 添加账户 → 其他
2. 选择"添加已订阅的日历"
3. 输入订阅链接：`http://your-domain:5000/calendar.ics`

### Google 日历
1. 打开Google日历
2. 点击左侧"其他日历"旁的"+"
3. 选择"通过网址"
4. 粘贴订阅链接

### Outlook
1. 文件 → 账户设置 → Internet日历
2. 点击"新增"
3. 输入订阅链接

### macOS 日历
1. 文件 → 新建日历订阅
2. 输入订阅链接

## 🔧 配置说明

### 环境变量
- `TZ`: 时区设置（默认：Asia/Shanghai）
- `PYTHONUNBUFFERED`: Python输出缓冲（默认：1）

### 数据存储
- 游戏数据保存在 `data/games_data.json`
- 日志文件保存在 `logs/` 目录
- 数据每24小时自动更新一次

## 📋 API接口

### 获取游戏列表
```
GET /api/games?days=30
```

### 获取服务状态
```
GET /api/status
```

### 手动更新数据
```
POST /api/update
```

## 🛠️ 开发说明

### 项目结构
```
game-calendar/
├── src/
│   ├── game_scraper.py     # 网页爬虫
│   ├── ical_generator.py   # iCal生成器
│   └── web_server.py       # Web服务
├── templates/
│   └── index.html          # 前端页面
├── docker-compose.yml      # Docker编排
├── Dockerfile             # Docker镜像
├── requirements.txt       # Python依赖
└── deploy.sh             # 部署脚本
```

### 自定义爬虫规则
编辑 `src/game_scraper.py` 中的选择器和解析规则：
- `extract_game_info()`: 修改游戏信息提取逻辑
- `parse_date()`: 调整日期解析规则
- `get_monthly_urls()`: 更改URL生成规则

### 自定义日历格式
编辑 `src/ical_generator.py`：
- `create_game_event()`: 修改事件创建逻辑
- 调整事件标题、描述、分类等格式

## 📊 监控和维护

### 查看日志
```bash
# 查看所有日志
docker-compose logs

# 实时查看日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs game-calendar
```

### 手动更新数据
```bash
curl -X POST http://localhost:5000/api/update
```

### 重启服务
```bash
docker-compose restart
```

## 🔒 生产环境建议

1. **使用HTTPS**：配置SSL证书
2. **设置域名**：修改 `nginx.conf` 中的 `server_name`
3. **限制访问**：添加防火墙规则
4. **定期备份**：备份 `data/` 目录
5. **监控服务**：使用健康检查监控服务状态

## ⚠️ 注意事项

- 本项目仅用于个人学习和使用
- 请遵守目标网站的robots.txt和使用条款
- 爬虫频率已限制，避免对目标网站造成压力
- 数据准确性依赖于源网站，可能存在延迟或错误

## 🐛 故障排除

### 服务无法启动
1. 检查端口是否被占用：`netstat -an | grep 5000`
2. 查看容器日志：`docker-compose logs`
3. 检查Docker和Docker Compose版本

### 数据更新失败
1. 检查网络连接
2. 查看爬虫日志
3. 验证目标网站是否可访问

### 日历订阅无法添加
1. 确认订阅链接可访问
2. 检查防火墙设置
3. 验证iCal格式是否正确

## 📄 许可证

MIT License - 详见 LICENSE 文件

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**数据来源：** [游民星空](https://ku.gamersky.com)  
**最后更新：** 2024年8月