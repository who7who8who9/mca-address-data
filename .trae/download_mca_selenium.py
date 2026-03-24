#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
使用Selenium爬取民政部行政区划代码网站数据
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import os
from datetime import datetime


def get_province_data():
    """获取省份数据"""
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
        
        page_source = driver.page_source
        
        with open('mca_html_content.html', 'w', encoding='utf-8') as f:
            f.write(page_source)
        print('页面源码已保存到 mca_html_content.html')
        
        provinces = []
        
        province_links = driver.find_elements(By.CSS_SELECTOR, 'a[href]')
        for link in province_links:
            href = link.get_attribute('href')
            text = link.text.strip()
            if href and text and len(text) <= 2:
                provinces.append({
                    'name': text,
                    'url': href
                })
                print(f'找到省份: {text} - {href}')
        
        return provinces
    
    except Exception as e:
        print(f'错误: {e}')
        return []
    finally:
        driver.quit()


def main():
    print('开始爬取民政部行政区划数据...')
    start_time = datetime.now()
    
    provinces = get_province_data()
    
    if provinces:
        if not os.path.exists('mca_json'):
            os.makedirs('mca_json')
        
        filepath = 'mca_json/provinces.json'
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(provinces, f, ensure_ascii=False, indent=2)
        print(f'\n已保存 {len(provinces)} 个省份到 {filepath}')
    else:
        print('未找到省份数据')
    
    end_time = datetime.now()
    print(f'爬取完成！用时: {(end_time - start_time).total_seconds():.2f}秒')


if __name__ == '__main__':
    main()
