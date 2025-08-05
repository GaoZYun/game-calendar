# 贡献指南

感谢您对游戏发售日历项目的关注！我们欢迎任何形式的贡献。

## 🤝 如何贡献

### 报告问题
- 在提交问题前，请先搜索现有的 Issues
- 使用问题模板，提供详细的环境信息和重现步骤
- 包含相关的日志和错误信息

### 提交代码
1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature-name`
3. 提交更改：`git commit -m "Add some feature"`
4. 推送到分支：`git push origin feature/your-feature-name`
5. 创建 Pull Request

### 代码规范
- 使用中文注释
- 遵循 PEP 8 代码风格
- 为新功能添加测试
- 更新相关文档

## 🎯 贡献方向

我们特别欢迎以下贡献：

### 功能改进
- 支持更多游戏平台（PS5, Switch, Steam等）
- 添加游戏评分和用户评论
- 实现游戏价格监控
- 支持多语言界面

### 技术优化
- 提高爬虫稳定性和容错能力
- 优化数据存储和缓存机制
- 改进Web界面用户体验
- 增加API功能

### 文档完善
- 改进安装和部署文档
- 添加API使用示例
- 编写用户使用指南
- 翻译英文文档

## 📋 开发环境设置

1. **克隆项目**
```bash
git clone https://github.com/your-username/game-calendar.git
cd game-calendar
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **启动开发服务**
```bash
cd src
python web_server.py
```

4. **使用Docker开发**
```bash
docker-compose up -d
```

## 🧪 测试

运行测试前确保所有依赖已安装：

```bash
# 运行爬虫测试
python src/game_scraper.py

# 测试API接口
curl http://localhost:5000/api/status
```

## 📝 提交信息规范

请使用清晰的提交信息：

- `feat: 添加新功能`
- `fix: 修复bug`
- `docs: 更新文档`
- `style: 代码格式调整`
- `refactor: 代码重构`
- `test: 添加测试`
- `chore: 构建过程或辅助工具的变动`

## 🎮 数据来源

本项目数据来源于游民星空，请确保：
- 遵守网站的robots.txt规则
- 控制请求频率，避免对服务器造成压力
- 仅用于个人学习和非商业用途

## 📄 许可证

通过贡献代码，您同意您的贡献将在 MIT 许可证下发布。

## 🙏 致谢

感谢所有为项目做出贡献的开发者！