#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏发售日历爬虫
"""

import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime, timedelta
from urllib.parse import urljoin, urlparse
import logging
import time
from typing import List, Dict, Optional

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class GameScraper:
    def __init__(self):
        self.base_url = "https://ku.gamersky.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_monthly_urls(self, months_ahead: int = 6) -> List[str]:
        """获取未来几个月的发售日历URL"""
        urls = []
        current_date = datetime.now()
        
        for i in range(months_ahead):
            # 按月递增，而不是固定30天
            if i == 0:
                date = current_date
            else:
                year = current_date.year
                month = current_date.month + i
                if month > 12:
                    year += month // 12
                    month = month % 12
                    if month == 0:
                        month = 12
                        year -= 1
                date = datetime(year, month, 1)
            
            month_url = f"{self.base_url}/release/xsx_{date.strftime('%Y%m')}/"
            urls.append(month_url)
        
        return urls
    
    def parse_date(self, date_str: str) -> Optional[datetime]:
        """解析日期字符串"""
        if not date_str:
            return None
        
        # 清理日期字符串
        date_str = re.sub(r'发行日期：|发售日期：', '', date_str.strip())
        
        # 匹配各种日期格式
        date_patterns = [
            r'(\d{4})年(\d{1,2})月(\d{1,2})日',
            r'(\d{4})-(\d{1,2})-(\d{1,2})',
            r'(\d{1,2})/(\d{1,2})/(\d{4})',
            r'(\d{4})/(\d{1,2})/(\d{1,2})',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, date_str)
            if match:
                try:
                    if '年' in pattern:
                        year, month, day = match.groups()
                    elif pattern.startswith(r'(\d{1,2})'):
                        month, day, year = match.groups()
                    else:
                        year, month, day = match.groups()
                    
                    return datetime(int(year), int(month), int(day))
                except ValueError:
                    continue
        
        # 处理"TBA"、"待定"等情况
        if any(keyword in date_str for keyword in ['TBA', '待定', '未定', '敬请期待']):
            return None
        
        logger.warning(f"无法解析日期: {date_str}")
        return None
    
    def scrape_games_from_url(self, url: str) -> List[Dict]:
        """从单个URL抓取游戏信息"""
        try:
            logger.info(f"正在抓取: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            games = []
            
            # 查找游戏列表容器：<ul class="PF">
            game_list = soup.find('ul', class_='PF')
            if not game_list:
                logger.warning(f"未找到游戏列表容器: {url}")
                return []
            
            # 查找所有游戏条目：<li class="lx1">
            game_containers = game_list.find_all('li', class_='lx1')
            
            for container in game_containers:
                game_info = self.extract_game_info(container)
                if game_info and game_info.get('name') and game_info.get('release_date'):
                    # 只保留未来的游戏
                    if game_info['release_date'] >= datetime.now():
                        games.append(game_info)
            
            logger.info(f"从 {url} 抓取到 {len(games)} 个游戏")
            return games
            
        except requests.RequestException as e:
            logger.error(f"请求错误 {url}: {e}")
            return []
        except Exception as e:
            logger.error(f"解析错误 {url}: {e}")
            return []
    
    def extract_game_info(self, container) -> Optional[Dict]:
        """从HTML容器中提取游戏信息"""
        try:
            # 提取游戏名称：.tit a
            title_elem = container.find('div', class_='tit')
            if not title_elem:
                return None
            
            name_elem = title_elem.find('a')
            if not name_elem:
                return None
            
            game_name = name_elem.get_text(strip=True)
            if not game_name or len(game_name) < 2:
                return None
            
            # 提取发售日期：包含"発行日期："的.txt div
            release_date = None
            txt_divs = container.find_all('div', class_='txt')
            for txt_div in txt_divs:
                text = txt_div.get_text(strip=True)
                if '发行日期：' in text:
                    release_date = self.parse_date(text)
                    break
            
            if not release_date:
                return None
            
            # 提取游戏链接
            game_url = name_elem.get('href', '')
            if game_url and not game_url.startswith('http'):
                game_url = urljoin(self.base_url, game_url)
            
            # 提取图片
            img_elem = container.find('img')
            image_url = ''
            if img_elem:
                image_url = img_elem.get('src', '')
                if image_url and not image_url.startswith('http'):
                    image_url = urljoin(self.base_url, image_url)
            
            # 提取其他信息
            genre = self.extract_genre(container)
            publisher = self.extract_publisher(container)
            platform = 'XSX'  # 固定为XSX，因为这是XSX页面
            
            # 提取简介
            description = ''
            intr_elem = container.find('div', class_='Intr')
            if intr_elem:
                p_elem = intr_elem.find('p')
                if p_elem:
                    description = p_elem.get_text(strip=True)[:200]
            
            return {
                'name': game_name,
                'release_date': release_date,
                'url': game_url,
                'image_url': image_url,
                'genre': genre,
                'publisher': publisher,
                'platform': platform,
                'description': description
            }
            
        except Exception as e:
            logger.error(f"提取游戏信息失败: {e}")
            return None
    
    def extract_genre(self, container) -> str:
        """提取游戏类型"""
        # 查找包含游戏类型的.txt div
        txt_divs = container.find_all('div', class_='txt')
        for txt_div in txt_divs:
            text = txt_div.get_text(strip=True)
            if '游戏类型：' in text:
                # 查找链接中的游戏类型
                genre_link = txt_div.find('a')
                if genre_link:
                    return genre_link.get_text(strip=True)
        
        return "其他"
    
    def extract_publisher(self, container) -> str:
        """提取发行商"""
        # 查找包含制作发行的.txt div
        txt_divs = container.find_all('div', class_='txt')
        for txt_div in txt_divs:
            text = txt_div.get_text(strip=True)
            if '制作发行：' in text:
                publisher = text.replace('制作发行：', '').strip()
                return publisher
        
        return ""
    
    def extract_platform(self, container) -> str:
        """提取平台信息"""
        platforms = ['PC', 'PS5', 'PS4', 'Xbox', 'Switch', 'Steam', 'Epic']
        text = container.get_text().upper()
        found_platforms = [p for p in platforms if p.upper() in text]
        return ', '.join(found_platforms) if found_platforms else "PC"
    
    def scrape_all_games(self) -> List[Dict]:
        """抓取所有未来的游戏发售信息"""
        all_games = []
        urls = self.get_monthly_urls()
        
        for url in urls:
            games = self.scrape_games_from_url(url)
            all_games.extend(games)
            time.sleep(1)  # 避免请求过快
        
        # 去重并排序
        unique_games = {}
        for game in all_games:
            key = game['name'].lower()
            if key not in unique_games:
                unique_games[key] = game
        
        # 按发售日期排序
        sorted_games = sorted(
            unique_games.values(),
            key=lambda x: x['release_date'] if x['release_date'] else datetime.max
        )
        
        # 只保留未来的游戏
        future_games = [
            game for game in sorted_games
            if game['release_date'] and game['release_date'] >= datetime.now()
        ]
        
        logger.info(f"总共抓取到 {len(all_games)} 个游戏，去重后 {len(unique_games)} 个，未来发售 {len(future_games)} 个")
        return future_games

if __name__ == "__main__":
    scraper = GameScraper()
    games = scraper.scrape_all_games()
    
    for game in games[:5]:  # 显示前5个游戏
        print(f"游戏: {game['name']}")
        print(f"发售日期: {game['release_date']}")
        print(f"平台: {game['platform']}")
        print(f"类型: {game['genre']}")
        print("-" * 50)