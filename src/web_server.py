#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏日历Web服务
"""

from flask import Flask, Response, render_template, jsonify, request
import json
import os
from datetime import datetime, timedelta
import logging
from game_scraper import GameScraper
from ical_generator import ICalGenerator
import threading
import time

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='../templates')

class GameCalendarService:
    def __init__(self):
        self.scraper = GameScraper()
        self.ical_generator = ICalGenerator()
        self.games_data = []
        self.last_update = None
        self.data_file = 'games_data.json'
        self.lock = threading.Lock()
        
        # 启动时加载数据
        self.load_data()
        
        # 如果没有数据或数据过旧，立即更新
        if not self.games_data or self.should_update():
            self.update_games_async()
    
    def load_data(self):
        """从文件加载游戏数据"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.games_data = data.get('games', [])
                    last_update_str = data.get('last_update')
                    if last_update_str:
                        self.last_update = datetime.fromisoformat(last_update_str)
                logger.info(f"加载了 {len(self.games_data)} 个游戏数据")
        except Exception as e:
            logger.error(f"加载数据失败: {e}")
            self.games_data = []
    
    def save_data(self):
        """保存游戏数据到文件"""
        try:
            # 转换datetime对象为字符串
            games_for_json = []
            for game in self.games_data:
                game_copy = game.copy()
                if game_copy.get('release_date') and hasattr(game_copy['release_date'], 'isoformat'):
                    game_copy['release_date'] = game_copy['release_date'].isoformat()
                games_for_json.append(game_copy)
            
            data = {
                'games': games_for_json,
                'last_update': self.last_update.isoformat() if self.last_update else None
            }
            
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"保存了 {len(self.games_data)} 个游戏数据")
        except Exception as e:
            logger.error(f"保存数据失败: {e}")
    
    def should_update(self) -> bool:
        """判断是否需要更新数据"""
        if not self.last_update:
            return True
        
        # 每天更新一次
        return datetime.now() - self.last_update > timedelta(hours=24)
    
    def update_games(self):
        """更新游戏数据"""
        try:
            logger.info("开始更新游戏数据...")
            with self.lock:
                new_games = self.scraper.scrape_all_games()
                
                # 转换日期格式用于JSON序列化
                for game in new_games:
                    if game.get('release_date') and isinstance(game['release_date'], str):
                        try:
                            game['release_date'] = datetime.fromisoformat(game['release_date'])
                        except:
                            pass
                
                self.games_data = new_games
                self.last_update = datetime.now()
                self.save_data()
            
            logger.info(f"更新完成，获取到 {len(self.games_data)} 个游戏")
        except Exception as e:
            logger.error(f"更新游戏数据失败: {e}")
    
    def update_games_async(self):
        """异步更新游戏数据"""
        thread = threading.Thread(target=self.update_games)
        thread.daemon = True
        thread.start()
    
    def get_games(self, days_ahead: int = None) -> list:
        """获取游戏列表"""
        with self.lock:
            if days_ahead:
                cutoff_date = datetime.now() + timedelta(days=days_ahead)
                return [
                    game for game in self.games_data
                    if (game.get('release_date') and 
                        isinstance(game['release_date'], datetime) and
                        datetime.now() <= game['release_date'] <= cutoff_date)
                ]
            return self.games_data.copy()
    
    def generate_ical(self, days_ahead: int = None) -> str:
        """生成iCal格式"""
        games = self.get_games(days_ahead)
        return self.ical_generator.generate_ical_string(games)

# 创建服务实例
calendar_service = GameCalendarService()

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/calendar.ics')
def calendar_ics():
    """完整游戏日历订阅"""
    try:
        ical_content = calendar_service.generate_ical()
        response = Response(ical_content, mimetype='text/calendar')
        response.headers['Content-Disposition'] = 'attachment; filename=game_calendar.ics'
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    except Exception as e:
        logger.error(f"生成日历失败: {e}")
        return jsonify({'error': '生成日历失败'}), 500

@app.route('/upcoming.ics')
def upcoming_ics():
    """近期游戏日历订阅（30天内）"""
    try:
        days = int(request.args.get('days', 30))
        ical_content = calendar_service.generate_ical(days)
        response = Response(ical_content, mimetype='text/calendar')
        response.headers['Content-Disposition'] = f'attachment; filename=upcoming_games_{days}days.ics'
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    except Exception as e:
        logger.error(f"生成近期日历失败: {e}")
        return jsonify({'error': '生成近期日历失败'}), 500

@app.route('/api/games')
def api_games():
    """API接口：获取游戏列表"""
    try:
        days = request.args.get('days', type=int)
        games = calendar_service.get_games(days)
        
        # 转换datetime为字符串用于JSON
        games_json = []
        for game in games:
            game_copy = game.copy()
            if game_copy.get('release_date') and hasattr(game_copy['release_date'], 'isoformat'):
                game_copy['release_date'] = game_copy['release_date'].isoformat()
            games_json.append(game_copy)
        
        return jsonify({
            'games': games_json,
            'count': len(games_json),
            'last_update': calendar_service.last_update.isoformat() if calendar_service.last_update else None
        })
    except Exception as e:
        logger.error(f"API错误: {e}")
        return jsonify({'error': 'API错误'}), 500

@app.route('/api/update', methods=['POST'])
def api_update():
    """API接口：手动更新数据"""
    try:
        calendar_service.update_games_async()
        return jsonify({'message': '更新已开始'})
    except Exception as e:
        logger.error(f"更新失败: {e}")
        return jsonify({'error': '更新失败'}), 500

@app.route('/api/status')
def api_status():
    """API接口：获取服务状态"""
    return jsonify({
        'status': 'running',
        'games_count': len(calendar_service.games_data),
        'last_update': calendar_service.last_update.isoformat() if calendar_service.last_update else None,
        'should_update': calendar_service.should_update()
    })

def scheduled_update():
    """定时更新任务"""
    while True:
        try:
            if calendar_service.should_update():
                calendar_service.update_games()
        except Exception as e:
            logger.error(f"定时更新失败: {e}")
        
        # 每天检查一次
        time.sleep(86400)

if __name__ == '__main__':
    # 启动定时更新线程
    update_thread = threading.Thread(target=scheduled_update)
    update_thread.daemon = True
    update_thread.start()
    
    # 启动Web服务
    app.run(host='0.0.0.0', port=5000, debug=False)