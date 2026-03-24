#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试API接口 - 修正版
"""

import requests
import json

session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
})

api_url = 'https://dmfw.mca.gov.cn/xzqh/getCodeList'

# 测试不同参数
test_cases = [
    {'parentCode': '0', 'tableName': 'Xzqh20251231', 'type': 2},
    {'parentCode': '11', 'tableName': 'Xzqh20251231', 'type': 2},
    {'parentCode': '13', 'tableName': 'Xzqh20251231', 'type': 2},
]

for i, params in enumerate(test_cases):
    print(f'\n测试 {i+1}: {params}')
    data = {
        'parentCode': params['parentCode'],
        'tableName': params['tableName'],
        'type': params['type'],
        'pageNum': 1,
        'pageSize': 10
    }
    
    try:
        response = session.post(api_url, data=data, timeout=10)
        response.encoding = 'utf-8'
        result = response.json()
        
        print(f'状态码: {result.get("status")}')
        print(f'数据量: {len(result.get("data", []))}')
        
        if result.get('data'):
            print('前3条数据:')
            for item in result['data'][:3]:
                print(f'  {item}')
        
    except Exception as e:
        print(f'错误: {e}')
        print(f'响应内容: {response.text[:500]}')
