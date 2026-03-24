#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
爬取民政部行政区划代码网站数据 - 完整版（包含省、市、县、乡四级）
"""

import requests
import json
import os
from datetime import datetime
from urllib.parse import urljoin


class MCAAddressCrawler:
    """爬取民政部行政区划代码"""
    
    def __init__(self):
        """初始化属性"""
        self.base_url = 'https://dmfw.mca.gov.cn/'
        self.api_url = 'https://dmfw.mca.gov.cn/xzqh/getCodeList'
        self.json_folder = 'mca_json'
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
        })
        
    def get_province_list(self):
        """获取省份列表"""
        print('正在获取省份列表...')
        provinces = []
        
        for code in ['11', '12', '13', '14', '15', '21', '22', '23', '31', '32', '33', '34', '35', 
                     '36', '37', '41', '42', '43', '44', '45', '46', '50', '51', '52', '53', '54',
                     '61', '62', '63', '64', '65', '81', '82']:
            if code == '82':
                provinces.append({
                    'code': code,
                    'name': '澳门特别行政区',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '81':
                provinces.append({
                    'code': code,
                    'name': '香港特别行政区',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '11':
                provinces.append({
                    'code': code,
                    'name': '北京市',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '12':
                provinces.append({
                    'code': code,
                    'name': '天津市',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '13':
                provinces.append({
                    'code': code,
                    'name': '河北省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '14':
                provinces.append({
                    'code': code,
                    'name': '山西省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '15':
                provinces.append({
                    'code': code,
                    'name': '内蒙古自治区',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '21':
                provinces.append({
                    'code': code,
                    'name': '辽宁省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '22':
                provinces.append({
                    'code': code,
                    'name': '吉林省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '23':
                provinces.append({
                    'code': code,
                    'name': '黑龙江省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '31':
                provinces.append({
                    'code': code,
                    'name': '上海市',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '32':
                provinces.append({
                    'code': code,
                    'name': '江苏省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '33':
                provinces.append({
                    'code': code,
                    'name': '浙江省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '34':
                provinces.append({
                    'code': code,
                    'name': '安徽省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '35':
                provinces.append({
                    'code': code,
                    'name': '福建省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '36':
                provinces.append({
                    'code': code,
                    'name': '江西省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '37':
                provinces.append({
                    'code': code,
                    'name': '山东省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '41':
                provinces.append({
                    'code': code,
                    'name': '河南省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '42':
                provinces.append({
                    'code': code,
                    'name': '湖北省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '43':
                provinces.append({
                    'code': code,
                    'name': '湖南省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '44':
                provinces.append({
                    'code': code,
                    'name': '广东省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '45':
                provinces.append({
                    'code': code,
                    'name': '广西壮族自治区',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '46':
                provinces.append({
                    'code': code,
                    'name': '海南省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '50':
                provinces.append({
                    'code': code,
                    'name': '重庆市',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '51':
                provinces.append({
                    'code': code,
                    'name': '四川省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '52':
                provinces.append({
                    'code': code,
                    'name': '贵州省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '53':
                provinces.append({
                    'code': code,
                    'name': '云南省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '54':
                provinces.append({
                    'code': code,
                    'name': '西藏自治区',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '61':
                provinces.append({
                    'code': code,
                    'name': '陕西省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '62':
                provinces.append({
                    'code': code,
                    'name': '甘肃省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '63':
                provinces.append({
                    'code': code,
                    'name': '青海省',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '64':
                provinces.append({
                    'code': code,
                    'name': '宁夏回族自治区',
                    'parent_code': '0',
                    'level': 1
                })
            elif code == '65':
                provinces.append({
                    'code': code,
                    'name': '新疆维吾尔自治区',
                    'parent_code': '0',
                    'level': 1
                })
        
        return provinces
    
    def get_city_list(self, parent_code):
        """获取地级市列表"""
        cities = []
        try:
            data = {
                'parentCode': parent_code,
                'pageNum': 1,
                'pageSize': 100
            }
            response = self.session.post(self.api_url, data=data, timeout=10)
            response.encoding = 'utf-8'
            result = response.json()
            
            if result.get('status') == 200:
                for item in result.get('data', []):
                    cities.append({
                        'code': item.get('code', ''),
                        'name': item.get('name', ''),
                        'parent_code': parent_code,
                        'level': 2
                    })
        except Exception as e:
            print(f'获取地级市失败 ({parent_code}): {e}')
        
        return cities
    
    def get_county_list(self, parent_code):
        """获取县级列表"""
        counties = []
        try:
            data = {
                'parentCode': parent_code,
                'pageNum': 1,
                'pageSize': 100
            }
            response = self.session.post(self.api_url, data=data, timeout=10)
            response.encoding = 'utf-8'
            result = response.json()
            
            if result.get('status') == 200:
                for item in result.get('data', []):
                    counties.append({
                        'code': item.get('code', ''),
                        'name': item.get('name', ''),
                        'parent_code': parent_code,
                        'level': 3
                    })
        except Exception as e:
            print(f'获取县级失败 ({parent_code}): {e}')
        
        return counties
    
    def get_town_list(self, parent_code):
        """获取乡镇级列表"""
        towns = []
        try:
            data = {
                'parentCode': parent_code,
                'pageNum': 1,
                'pageSize': 100
            }
            response = self.session.post(self.api_url, data=data, timeout=10)
            response.encoding = 'utf-8'
            result = response.json()
            
            if result.get('status') == 200:
                for item in result.get('data', []):
                    towns.append({
                        'code': item.get('code', ''),
                        'name': item.get('name', ''),
                        'parent_code': parent_code,
                        'level': 4
                    })
        except Exception as e:
            print(f'获取乡镇级失败 ({parent_code}): {e}')
        
        return towns
    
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
        
        # 获取省份列表
        print('\n1. 获取省份列表...')
        provinces = self.get_province_list()
        all_data['provinces'] = provinces
        self.save_to_json(provinces, 'provinces.json')
        print(f'   找到 {len(provinces)} 个省份')
        
        # 获取地级市
        print('\n2. 获取地级市列表...')
        for province in provinces:
            print(f'   正在获取 {province["name"]} 的地级市...')
            cities = self.get_city_list(province['code'])
            all_data['cities'].extend(cities)
            print(f'   {province["name"]}: 找到 {len(cities)} 个地级市')
        
        self.save_to_json(all_data['cities'], 'cities.json')
        print(f'   总计: {len(all_data["cities"])} 个地级市')
        
        # 获取县级
        print('\n3. 获取县级列表...')
        for city in all_data['cities']:
            print(f'   正在获取 {city["name"]} 的县级...')
            counties = self.get_county_list(city['code'])
            all_data['counties'].extend(counties)
            print(f'   {city["name"]}: 找到 {len(counties)} 个县级')
        
        self.save_to_json(all_data['counties'], 'counties.json')
        print(f'   总计: {len(all_data["counties"])} 个县级')
        
        # 获取乡镇级
        print('\n4. 获取乡镇级列表...')
        for county in all_data['counties']:
            print(f'   正在获取 {county["name"]} 的乡镇级...')
            towns = self.get_town_list(county['code'])
            all_data['towns'].extend(towns)
            print(f'   {county["name"]}: 找到 {len(towns)} 个乡镇级')
        
        self.save_to_json(all_data['towns'], 'towns.json')
        print(f'   总计: {len(all_data["towns"])} 个乡镇级')
        
        # 保存完整数据
        self.save_to_json(all_data, 'all_data.json')
        
        end_time = datetime.now()
        print(f'\n爬取完成！用时: {(end_time - start_time).total_seconds():.2f}秒')
        print(f'统计:')
        print(f'  省份: {len(all_data["provinces"])} 个')
        print(f'  地级市: {len(all_data["cities"])} 个')
        print(f'  县级: {len(all_data["counties"])} 个')
        print(f'  乡镇级: {len(all_data["towns"])} 个')


if __name__ == '__main__':
    print('开始执行……')
    crawler = MCAAddressCrawler()
    crawler.run()
    print('程序执行结束！')
