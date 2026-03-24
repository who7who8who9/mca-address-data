#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试API接口 - 完整版
"""

import requests
import json

session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
})

api_url = 'https://dmfw.mca.gov.cn/xzqh/getCodeList'

# 测试完整参数
data = {
    'parentCode': '0',
    'placeCode': '',
    'title': '',
    'tableName': 'Xzqh20251231',
    'type': 2,
    'pageNum': 1,
    'pageSize': 10
}

print('发送请求:')
print(json.dumps(data, ensure_ascii=False, indent=2))

try:
    response = session.post(api_url, data=data, timeout=10)
    print(f'\n响应状态码: {response.status_code}')
    print(f'响应头: {dict(response.headers)}')
    
    response.encoding = 'utf-8'
    result = response.json()
    
    print(f'\n响应内容:')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
except Exception as e:
    print(f'错误: {e}')
    try:
        print(f'响应文本: {response.text[:1000]}')
    except:
        pass
