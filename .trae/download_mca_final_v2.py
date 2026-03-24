#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
爬取民政部行政区划代码网站数据 - 完整版v2
"""

import requests
import json
import os
from datetime import datetime


class MCAAddressCrawler:
    """爬取民政部行政区划代码"""
    
    def __init__(self):
        """初始化属性"""
        self.api_url = 'https://dmfw.mca.gov.cn/xzqh/getCodeList'
        self.json_folder = 'mca_json'
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
        })
        self.table_name = 'Xzqh20251231'
        
    def get_xzqh_list(self, parent_code, area_type=2):
        """获取行政区划列表"""
        data = {
            'parentCode': parent_code,
            'placeCode': '',
            'title': '',
            'tableName': self.table_name,
            'type': area_type,
            'pageNum': 1,
            'pageSize': 500
        }
        
        try:
            response = self.session.post(self.api_url, data=data, timeout=10)
            response.encoding = 'utf-8'
            result = response.json()
            
            if result.get('status') == 200:
                return result.get('data', [])
        except Exception as e:
            print(f'请求失败 (parentCode={parent_code}): {e}')
        
        return []
    
    def crawl_province(self, parent_code='0', level=1):
        """爬取指定级别的行政区划"""
        print(f'正在获取 level={level}, parentCode={parent_code} 的数据...')
        data = self.get_xzqh_list(parent_code)
        
        results = []
        for item in data:
            results.append({
                'code': item.get('code', ''),
                'name': item.get('name', ''),
                'parent_code': parent_code,
                'level': item.get('level', level),
                'name_path': item.get('namePath', ''),
                'year': item.get('year', 0)
            })
        
        print(f'  获取到 {len(results)} 条数据')
        return results
    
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
        
        all_data = {
            'provinces': [],
            'cities': [],
            'counties': [],
            'towns': []
        }
        
        # 爬取省份 (level=1)
        print('\n1. 爬取省份数据...')
        all_data['provinces'] = self.crawl_province(parent_code='0', level=1)
        self.save_to_json(all_data['provinces'], 'provinces.json')
        
        # 爬取地级市 (level=2)
        print('\n2. 爬取地级市数据...')
        for province in all_data['provinces']:
            code = province['code']
            if code and len(code) == 12 and code.endswith('00000000'):
                cities = self.crawl_province(parent_code=code, level=2)
                all_data['cities'].extend(cities)
        
        self.save_to_json(all_data['cities'], 'cities.json')
        print(f'\n  地级市总计: {len(all_data["cities"])} 个')
        
        # 爬取县级 (level=3)
        print('\n3. 爬取县级数据...')
        for city in all_data['cities']:
            code = city['code']
            if code and len(code) == 12 and code.endswith('00000'):
                counties = self.crawl_province(parent_code=code, level=3)
                all_data['counties'].extend(counties)
        
        self.save_to_json(all_data['counties'], 'counties.json')
        print(f'\n  县级总计: {len(all_data["counties"])} 个')
        
        # 爬取乡镇级 (level=4)
        print('\n4. 爬取乡镇级数据...')
        for county in all_data['counties']:
            code = county['code']
            if code and len(code) == 12:
                towns = self.crawl_province(parent_code=code, level=4)
                all_data['towns'].extend(towns)
        
        self.save_to_json(all_data['towns'], 'towns.json')
        print(f'\n  乡镇级总计: {len(all_data["towns"])} 个')
        
        # 保存完整数据
        self.save_to_json(all_data, 'all_data.json')
        
        end_time = datetime.now()
        print(f'\n爬取完成！用时: {(end_time - start_time).total_seconds():.2f}秒')
        print(f'\n统计:')
        print(f'  省份: {len(all_data["provinces"])} 个')
        print(f'  地级市: {len(all_data["cities"])} 个')
        print(f'  县级: {len(all_data["counties"])} 个')
        print(f'  乡镇级: {len(all_data["towns"])} 个')


if __name__ == '__main__':
    print('开始执行……')
    crawler = MCAAddressCrawler()
    crawler.run()
    print('程序执行结束！')
