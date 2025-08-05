#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
iCal日历生成器
"""

from icalendar import Calendar, Event
from datetime import datetime, timedelta
import pytz
import uuid
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class ICalGenerator:
    def __init__(self):
        self.timezone = pytz.timezone('Asia/Shanghai')
    
    def create_calendar(self, games: List[Dict]) -> Calendar:
        """创建iCal日历"""
        cal = Calendar()
        
        # 设置日历属性
        cal.add('prodid', '-//游戏发售日历//Game Release Calendar//CN')
        cal.add('version', '2.0')
        cal.add('calscale', 'GREGORIAN')
        cal.add('method', 'PUBLISH')
        cal.add('x-wr-calname', '游戏发售日历')
        cal.add('x-wr-caldesc', '来自游民星空的游戏发售日历')
        cal.add('x-wr-timezone', 'Asia/Shanghai')
        
        # 添加游戏事件
        for game in games:
            if game.get('release_date'):
                event = self.create_game_event(game)
                if event:
                    cal.add_component(event)
        
        logger.info(f"生成了包含 {len(games)} 个游戏的日历")
        return cal
    
    def create_game_event(self, game: Dict) -> Event:
        """为单个游戏创建日历事件"""
        try:
            event = Event()
            
            # 基本信息
            event.add('uid', str(uuid.uuid4()))
            event.add('dtstamp', datetime.now(self.timezone))
            
            # 游戏发售日期
            release_date = game['release_date']
            if isinstance(release_date, str):
                release_date = datetime.fromisoformat(release_date)
            
            # 设置为全天事件
            event.add('dtstart', release_date.date())
            event.add('dtend', (release_date + timedelta(days=1)).date())
            
            # 事件标题
            title = f"🎮 {game['name']} 发售"
            if game.get('platform'):
                title += f" ({game['platform']})"
            event.add('summary', title)
            
            # 事件描述
            description_parts = []
            
            if game.get('genre'):
                description_parts.append(f"游戏类型：{game['genre']}")
            
            if game.get('publisher'):
                description_parts.append(f"发行商：{game['publisher']}")
            
            if game.get('platform'):
                description_parts.append(f"平台：{game['platform']}")
            
            if game.get('url'):
                description_parts.append(f"详情链接：{game['url']}")
            
            if game.get('description'):
                description_parts.append(f"\\n简介：{game['description'][:100]}...")
            
            event.add('description', '\\n'.join(description_parts))
            
            # 分类
            if game.get('genre'):
                event.add('categories', [game['genre'], '游戏', '发售'])
            else:
                event.add('categories', ['游戏', '发售'])
            
            # 位置信息
            if game.get('platform'):
                event.add('location', f"平台：{game['platform']}")
            
            # 提醒设置（发售当天提醒）
            event.add('X-APPLE-STRUCTURED-LOCATION', 'TITLE:游戏发售')
            
            return event
            
        except Exception as e:
            logger.error(f"创建事件失败 {game.get('name', 'Unknown')}: {e}")
            return None
    
    def generate_ical_string(self, games: List[Dict]) -> str:
        """生成iCal格式字符串"""
        calendar = self.create_calendar(games)
        return calendar.to_ical().decode('utf-8')
    
    def save_to_file(self, games: List[Dict], filename: str = 'game_calendar.ics'):
        """保存iCal文件"""
        try:
            ical_content = self.generate_ical_string(games)
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(ical_content)
            
            logger.info(f"iCal文件已保存到: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"保存iCal文件失败: {e}")
            return False
    
    def get_upcoming_games(self, games: List[Dict], days_ahead: int = 30) -> List[Dict]:
        """获取未来指定天数内的游戏"""
        cutoff_date = datetime.now() + timedelta(days=days_ahead)
        
        upcoming = []
        for game in games:
            if (game.get('release_date') and 
                datetime.now() <= game['release_date'] <= cutoff_date):
                upcoming.append(game)
        
        return sorted(upcoming, key=lambda x: x['release_date'])

if __name__ == "__main__":
    # 测试代码
    from game_scraper import GameScraper
    
    scraper = GameScraper()
    games = scraper.scrape_all_games()
    
    generator = ICalGenerator()
    
    # 生成完整日历
    generator.save_to_file(games, 'game_calendar.ics')
    
    # 生成近期游戏日历
    upcoming_games = generator.get_upcoming_games(games, 30)
    generator.save_to_file(upcoming_games, 'upcoming_games.ics')
    
    print(f"生成了包含 {len(games)} 个游戏的完整日历")
    print(f"生成了包含 {len(upcoming_games)} 个游戏的近期日历")