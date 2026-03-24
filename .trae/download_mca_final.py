#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
爬取民政部行政区划代码网站数据 - 最终版
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import os
from datetime import datetime


def main():
    url = 'https://dmfw.mca.gov.cn/XzqhVersionPublish.html'
    
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    driver = webdriver.Chrome(options=options)
    
    try:
        print(f'正在访问: {url}')
        driver.get(url)
        
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, 'body'))
        )
        
        provinces = []
        
        province_elements = driver.find_elements(By.CSS_SELECTOR, '.provinceBtn')
        print(f'找到 {len(province_elements)} 个省份按钮')
        
        for elem in province_elements:
            code = elem.get_attribute('code')
            val = elem.get_attribute('val')
            text = elem.text.strip()
            
            provinces.append({
                'code': code,
                'name': val,
                'short_name': text
            })
            print(f'{code} - {val} ({text})')
        
        if provinces:
            if not os.path.exists('mca_json'):
                os.makedirs('mca_json')
            
            filepath = 'mca_json/provinces.json'
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(provinces, f, ensure_ascii=False, indent=2)
            print(f'\n已保存 {len(provinces)} 个省份到 {filepath}')
            
            print('\n省份列表:')
            for p in provinces:
                print(f'  {p["code"]}: {p["name"]}')
        else:
            print('未找到省份数据')
    
    except Exception as e:
        print(f'错误: {e}')
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()


if __name__ == '__main__':
    print('开始爬取民政部行政区划数据...')
    start_time = datetime.now()
    main()
    end_time = datetime.now()
    print(f'\n爬取完成！用时: {(end_time - start_time).total_seconds():.2f}秒')
