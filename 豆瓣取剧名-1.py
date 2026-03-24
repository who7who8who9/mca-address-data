import re
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from fake_useragent import UserAgent
import logging
import os
from datetime import datetime
from typing import List, Dict, Tuple, Optional

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('douban_scraper.log')
    ]
)

class DoubanMovie:
    """豆瓣影视剧数据模型"""
    def __init__(self):
        self.title = ""
        self.rating = ""
        self.director = ""
        self.actors = []  # 演员列表
        self.genres = []   # 类型列表
        self.release_date = ""
        self.country = ""
        self.language = ""
        self.episodes = ""
        self.runtime = ""
        self.aka_names = []  # 又名列表
        self.imdb = ""
        self.url = ""
    
    def to_main_dict(self) -> Dict:
        """转换为主表数据字典"""
        return {
            '标题': self.title,
            '评分': self.rating,
            '导演': self.director,
            '主演': ', '.join(self.actors),
            '类型': '，'.join(self.genres),
            '上映日期': self.release_date,
            '制片国家/地区': self.country,
            '语言': self.language,
            '集数': self.episodes,
            '单集片长': self.runtime,
            '又名': ' / '.join(self.aka_names),
            'IMDb': self.imdb,
            '链接': self.url,
            '更新时间': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def to_actor_list(self) -> List[Dict]:
        """转换为演员表数据列表"""
        return [{
            '标题': self.title,
            '演员': actor,
            '评分': self.rating,
            '导演': self.director,
            '类型': '，'.join(self.genres),
            '上映日期': self.release_date,
            '制片国家/地区': self.country,
            '语言': self.language,
            '集数': self.episodes,
            '单集片长': self.runtime,
            'IMDb': self.imdb
        } for actor in self.actors]
    
    def to_aka_list(self) -> List[Dict]:
        """转换为又名表数据列表"""
        return [{
            '标题': self.title,
            '又名': aka,
            '评分': self.rating,
            '导演': self.director,
            '上映日期': self.release_date,
            '制片国家/地区': self.country,
            '语言': self.language,
            '集数': self.episodes,
            '单集片长': self.runtime,
            'IMDb': self.imdb
        } for aka in self.aka_names]
    
    def to_genre_list(self) -> List[Dict]:
        """转换为类型表数据列表"""
        return [{
            '标题': self.title,
            '类型': genre,
            '评分': self.rating,
            '导演': self.director,
            '上映日期': self.release_date,
            '制片国家/地区': self.country,
            '语言': self.language,
            '集数': self.episodes,
            '单集片长': self.runtime,
            'IMDb': self.imdb
        } for genre in self.genres]


class DoubanScraper:
    """豆瓣影视剧信息爬取器"""
    
    def __init__(self, output_dir: str = '.'):
        self.output_dir = os.path.abspath(output_dir)
        self.ua = UserAgent()
        self.init_output_directory()
    
    def init_output_directory(self):
        """初始化输出目录"""
        os.makedirs(self.output_dir, exist_ok=True)
        logging.info(f"输出目录设置为: {self.output_dir}")
        
        # 创建四个独立的Excel文件路径
        self.main_file = os.path.join(self.output_dir, "影视剧信息.xlsx")
        self.actor_file = os.path.join(self.output_dir, "演员信息.xlsx")
        self.aka_file = os.path.join(self.output_dir, "又名信息.xlsx")
        self.genre_file = os.path.join(self.output_dir, "类型信息.xlsx")
        
        # 初始化文件（如果不存在则创建）
        self.init_file(self.main_file, self.get_columns_for_sheet('main'))
        self.init_file(self.actor_file, self.get_columns_for_sheet('actor'))
        self.init_file(self.aka_file, self.get_columns_for_sheet('aka'))
        self.init_file(self.genre_file, self.get_columns_for_sheet('genre'))
    
    def init_file(self, file_path: str, columns: List[str]):
        """初始化Excel文件，确保文件存在且包含正确列名"""
        if not os.path.exists(file_path):
            pd.DataFrame(columns=columns).to_excel(file_path, index=False)
            logging.info(f"已创建新文件: {file_path}")
    
    def get_columns_for_sheet(self, sheet_type: str) -> List[str]:
        """获取各工作表的列名"""
        if sheet_type == 'main':
            return ['标题', '评分', '导演', '主演', '类型', '上映日期', '制片国家/地区', 
                    '语言', '集数', '单集片长', '又名', 'IMDb', '链接', '更新时间']
        elif sheet_type == 'actor':
            return ['标题', '演员', '评分', '导演', '类型', '上映日期', '制片国家/地区', 
                    '语言', '集数', '单集片长', 'IMDb']
        elif sheet_type == 'aka':
            return ['标题', '又名', '评分', '导演', '上映日期', '制片国家/地区', 
                    '语言', '集数', '单集片长', 'IMDb']
        elif sheet_type == 'genre':
            return ['标题', '类型', '评分', '导演', '上映日期', '制片国家/地区', 
                    '语言', '集数', '单集片长', 'IMDb']
        return []
    
    def scrape_douban(self, url: str) -> Optional[DoubanMovie]:
        """爬取豆瓣影视剧信息"""
        headers = {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive'
        }
        
        movie = DoubanMovie()
        movie.url = url
        
        try:
            # 添加随机延迟避免被封
            time.sleep(random.uniform(1.0, 3.0))
            
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code != 200:
                logging.error(f"请求失败，状态码: {response.status_code}, URL: {url}")
                return None
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 标题
            title_span = soup.find('span', property='v:itemreviewed')
            movie.title = title_span.text.strip() if title_span else ""
            
            # 评分
            rating_tag = soup.find('strong', property='v:average')
            movie.rating = rating_tag.text.strip() if rating_tag else "暂无评分"
            
            # 导演
            director_tag = soup.find('a', rel='v:directedBy')
            movie.director = director_tag.text.strip() if director_tag else ""
            
            # 演员
            actor_tags = soup.find_all('a', rel='v:starring')
            movie.actors = [a.text.strip() for a in actor_tags if a.text.strip()]
            
            # 类型
            genre_tags = soup.find_all('span', property='v:genre')
            movie.genres = [g.text.strip() for g in genre_tags if g.text.strip()]
            
            # 上映日期
            release_tag = soup.find('span', property='v:initialReleaseDate')
            movie.release_date = release_tag.text.strip() if release_tag else ""
            
            # 国家/地区
            country_tag = soup.find('span', string='制片国家/地区:')
            movie.country = country_tag.next_sibling.strip() if country_tag else ""
            
            # 语言
            language_tag = soup.find('span', string='语言:')
            movie.language = language_tag.next_sibling.strip() if language_tag else ""
            
            # 集数
            episodes_tag = soup.find('span', string='集数:')
            movie.episodes = episodes_tag.next_sibling.strip() if episodes_tag else ""
            
            # 单集片长
            runtime_tag = soup.find('span', string='单集片长:') or soup.find('span', string='片长:')
            movie.runtime = runtime_tag.next_sibling.strip() if runtime_tag else ""
            
            # 又名
            aka_tag = soup.find('span', string='又名:')
            if aka_tag and aka_tag.next_sibling:
                akas = aka_tag.next_sibling.strip().split(' / ')
                movie.aka_names = [a.strip() for a in akas if a.strip()]
            
            # IMDb
            imdb_tag = soup.find('span', string='IMDb:')
            if imdb_tag and imdb_tag.next_sibling:
                movie.imdb = imdb_tag.next_sibling.strip()
            
            return movie
            
        except Exception as e:
            logging.error(f"爬取过程中发生错误: {str(e)}", exc_info=True)
            return None
    
    def save_to_files(self, movie: DoubanMovie):
        """将数据保存到四个独立的Excel文件"""
        try:
            # 读取所有文件
            main_df = pd.read_excel(self.main_file)
            actor_df = pd.read_excel(self.actor_file)
            aka_df = pd.read_excel(self.aka_file)
            genre_df = pd.read_excel(self.genre_file)
            
            # 删除旧记录
            main_mask = main_df['链接'] == movie.url
            actor_mask = actor_df['标题'] == movie.title
            aka_mask = aka_df['标题'] == movie.title
            genre_mask = genre_df['标题'] == movie.title
            
            # 删除主表记录
            if not main_df.empty and main_mask.any():
                main_df = main_df[~main_mask]
            # 删除相关表记录
            if not actor_df.empty and actor_mask.any():
                actor_df = actor_df[~actor_mask]
            if not aka_df.empty and aka_mask.any():
                aka_df = aka_df[~aka_mask]
            if not genre_df.empty and genre_mask.any():
                genre_df = genre_df[~genre_mask]
            
            # 添加新记录
            main_df = pd.concat([main_df, pd.DataFrame([movie.to_main_dict()])], ignore_index=True)
            
            # 添加演员信息
            if movie.actors:
                actor_df = pd.concat([actor_df, pd.DataFrame(movie.to_actor_list())], ignore_index=True)
            
            # 添加又名信息
            if movie.aka_names:
                aka_df = pd.concat([aka_df, pd.DataFrame(movie.to_aka_list())], ignore_index=True)
            
            # 添加类型信息
            if movie.genres:
                genre_df = pd.concat([genre_df, pd.DataFrame(movie.to_genre_list())], ignore_index=True)
            
            # 保存到文件
            main_df.to_excel(self.main_file, index=False)
            actor_df.to_excel(self.actor_file, index=False)
            aka_df.to_excel(self.aka_file, index=False)
            genre_df.to_excel(self.genre_file, index=False)
            
            return True
            
        except Exception as e:
            logging.error(f"保存文件时发生错误: {str(e)}", exc_info=True)
            return False
    
    def run(self):
        """运行主程序"""
        print(f"数据将保存到目录: {self.output_dir}")
        print(f"四个独立文件: \n  - {self.main_file}\n  - {self.actor_file}\n  - {self.aka_file}\n  - {self.genre_file}")
        
        url_pattern = re.compile(r'^https?://movie\.douban\.com/subject/\d+/')
        
        while True:
            douban_url = input('\n请输入豆瓣影视剧链接，输入 end 退出: ').strip()
            if douban_url.lower() == 'end':
                break
            
            if not url_pattern.match(douban_url):
                print('输入的不是有效的豆瓣影视剧URL，请重新输入。')
                continue
            
            movie = self.scrape_douban(douban_url)
            if movie:
                success = self.save_to_files(movie)
                if success:
                    print(f'"{movie.title}"的数据已保存到以下文件:')
                    print(f"  - 影视剧信息: {self.main_file}")
                    print(f"  - 演员信息: {self.actor_file}")
                    print(f"  - 又名信息: {self.aka_file}")
                    print(f"  - 类型信息: {self.genre_file}")
                else:
                    print('数据保存失败，请查看日志文件。')
            else:
                print('爬取数据失败，请检查URL是否正确或查看日志文件。')


if __name__ == '__main__':
    # 获取用户指定的输出目录
    default_dir = os.path.join(os.path.expanduser('~'), 'DoubanData')
    user_dir = input(f"请输入保存目录（直接回车使用默认目录 {default_dir}）: ").strip()
    output_dir = user_dir if user_dir else default_dir
    
    # 创建爬虫实例并运行
    scraper = DoubanScraper(output_dir)
    scraper.run()
    
    print("\n程序运行结束。所有数据文件已保存到指定目录。")