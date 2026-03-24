#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
爬取民政部行政区划代码网站数据
"""

import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime


class GetMCAAddress:
    """爬取民政部行政区划代码"""
    
    def __init__(self):
        """初始化属性"""
        self.url = 'https://dmfw.mca.gov.cn/XzqhVersionPublish.html'
        self.json_folder = 'mca_json'
        self.session = requests.Session()
        
    def get_html(self, url):
        """请求html页面信息"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        try:
            response = self.session.get(url=url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            html = response.text
            return html
        except Exception as e:
            print(f'请求失败: {e}')
            return ''
    
    def get_province_list(self):
        """获取省份列表"""
        html = self.get_html(self.url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'lxml')
        province_list = []
        
        # 查找所有省份链接
        province_links = soup.select('a[href*="XzqhVersionPublish"]')
        for link in province_links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if href and text and len(text) <= 2:
                full_url = f"https://dmfw.mca.gov.cn/{href}" if href.startswith('/') else href
                province_list.append({
                    'name': text,
                    'url': full_url,
                    'code': '',
                    'parent_code': '0',
                    'level': 1
                })
        
        return province_list
    
    def save_to_json(self, data, filename):
        """保存数据到JSON文件"""
        if not os.path.exists(self.json_folder):
            os.makedirs(self.json_folder)
        
        filepath = os.path.join(self.json_folder, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f'已保存: {filepath}')
    
    def run(self):
        """执行爬取"""
        print('开始爬取民政部行政区划数据...')
        start_time = datetime.now()
        
        # 获取省份列表
        provinces = self.get_province_list()
        print(f'找到 {len(provinces)} 个省份')
        
        # 保存省份数据
        self.save_to_json(provinces, 'provinces.json')
        
        end_time = datetime.now()
        print(f'爬取完成！用时: {(end_time - start_time).total_seconds():.2f}秒')


if __name__ == '__main__':
    print('开始执行……')
    crawler = GetMCAAddress()
    crawler.run()
    print('程序执行结束！')
