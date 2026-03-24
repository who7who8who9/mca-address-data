import re
# 已有导入，无需重复添加，保留原代码
import requests  # 确保导入 requests 库，用于正则匹配 IMDb 链接quests
from bs4 import BeautifulSoup
import pandas as pd


def scrape_douban(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.find('span', property='v:itemreviewed').text.strip() if soup.find('span', property='v:itemreviewed') else ''
        rating = soup.find('strong', property='v:average').text.strip() if soup.find('strong', property='v:average') else ''
        director = soup.find('a', rel='v:directedBy').text.strip() if soup.find('a', rel='v:directedBy') else ''
        actors = [a.text.strip() for a in soup.find_all('a', rel='v:starring')]
        actors_str = ', '.join(actors)
        genre = [g.text.strip() for g in soup.find_all('span', property='v:genre')]
        genre_str = '，'.join(genre)
        release_date = soup.find('span', property='v:initialReleaseDate').text.strip() if soup.find('span', property='v:initialReleaseDate') else ''
        # 新增字段提取
        country = soup.find('span', string='制片国家/地区:').next_sibling.strip() if soup.find('span', string='制片国家/地区:') else ''
        language = soup.find('span', string='语言:').next_sibling.strip() if soup.find('span', string='语言:') else ''
        episodes = soup.find('span', string='集数:').next_sibling.strip() if soup.find('span', string='集数:') else ''
        runtime = soup.find('span', string='单集片长:').next_sibling.strip() if soup.find('span', string='单集片长:') else ''
        aka = soup.find('span', string='又名:').next_sibling.strip() if soup.find('span', string='又名:') else ''
        imdb = soup.find('span', string='IMDb:').next_sibling.strip() if soup.find('span', string='IMDb:') else ''
        return title, rating, director, actors_str, genre_str, release_date, country, language, episodes, runtime, aka, imdb
    else:
        print(f'请求失败，状态码: {response.status_code}')
        return None, None, None, None, None, None



def save_to_excel(title, rating, director, actors, genre_str, release_date, country, language, episodes, runtime, aka, imdb, excel_path):
    try:
        existing_df = pd.read_excel(excel_path, sheet_name='影视剧信息')
    except FileNotFoundError:
        existing_df = pd.DataFrame()
    # 判断剧集是否已存在，假设通过标题和链接判断
    mask = existing_df[(existing_df['标题'] == title) & (existing_df['链接'] == douban_url)].index
    try:
        existing_actor_df = pd.read_excel(excel_path, sheet_name='演员信息')
    except FileNotFoundError:
        existing_actor_df = pd.DataFrame()
    # 处理演员信息，删除已存在剧集的演员信息
    if not mask.empty:
        existing_actor_df = existing_actor_df[~existing_actor_df['标题'].isin([title])]
    actor_list = actors.split(', ')
    actor_data = []
    for actor in actor_list:
        actor_data.append({
            '标题': title,
            '演员': actor,
            '评分': rating,
            '导演': director,
            '类型': genre_str,
            '上映日期': release_date,
            '制片国家/地区': country,
            '语言': language,
            '集数': episodes,
            '单集片长': runtime,
            '又名': aka,
            'IMDb': imdb
        })
    actor_df = pd.DataFrame(actor_data)
    data = {
            '标题': [title],
            '评分': [rating],
            '导演': [director],
            '主演': [actors],
            '类型': [genre_str],
            '上映日期': [release_date],
            '制片国家/地区': [country],
            '语言': [language],
            '集数': [episodes],
            '单集片长': [runtime],
            '又名': [aka],
            'IMDb': [imdb],
            '链接': [douban_url]
        }
    try:
        existing_df = pd.read_excel(excel_path, sheet_name='影视剧信息')
    except FileNotFoundError:
        existing_df = pd.DataFrame()
    data = {
            '标题': [title],
            '评分': [rating],
            '导演': [director],
            '主演': [actors],
            '类型': [genre_str],
            '上映日期': [release_date],
            '制片国家/地区': [country],
            '语言': [language],
            '集数': [episodes],
            '单集片长': [runtime],
            '又名': [aka],
            'IMDb': [imdb],
            '链接': [douban_url]
        }
    new_df = pd.DataFrame(data)
    # 判断剧集是否已存在，假设通过标题和链接判断
    mask = existing_df[(existing_df['标题'] == title) & (existing_df['链接'] == douban_url)].index
    if not mask.empty:
        existing_df = existing_df.drop(mask)
    combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    with pd.ExcelWriter(excel_path, mode='a', if_sheet_exists='replace') as writer:
        combined_df.to_excel(writer, sheet_name='影视剧信息', index=False)
        try:
            existing_actor_df = pd.read_excel(excel_path, sheet_name='演员信息')
        except FileNotFoundError:
            existing_actor_df = pd.DataFrame()
        if not mask.empty:
            existing_actor_df = existing_actor_df[~existing_actor_df['标题'].isin([title])]
        combined_actor_df = pd.concat([existing_actor_df, actor_df], ignore_index=True)
        combined_actor_df.to_excel(writer, sheet_name='演员信息', index=False)

        try:
            existing_aka_df = pd.read_excel(excel_path, sheet_name='又名信息')
        except FileNotFoundError:
            existing_aka_df = pd.DataFrame()
        # 处理又名信息，删除已存在剧集的又名信息
        if not mask.empty:
            existing_aka_df = existing_aka_df[~existing_aka_df['标题'].isin([title])]
        # 生成又名表
        aka_list = aka.split(' / ') 
        aka_data = []
        for item in aka_list:
            aka_data.append({
                '标题': title,
                '又名': item,
                '评分': rating,
                '导演': director,
                '上映日期': release_date,
                '制片国家/地区': country,
                '语言': language,
                '集数': episodes,
                '单集片长': runtime,
                'IMDb': imdb
            })
        aka_df = pd.DataFrame(aka_data)
        try:
            existing_aka_df = pd.read_excel(excel_path, sheet_name='又名信息')
        except FileNotFoundError:
            existing_aka_df = pd.DataFrame()
        if not mask.empty:
            existing_aka_df = existing_aka_df[~existing_aka_df['标题'].isin([title])]
        combined_aka_df = pd.concat([existing_aka_df, aka_df], ignore_index=True)
        combined_aka_df.to_excel(writer, sheet_name='又名信息', index=False)

        # 生成类型表
        genre_data = []
        for item in genre_str.split('，'):
            genre_data.append({
                '标题': title,
                '类型': item,
                '评分': rating,
                '导演': director,
                '上映日期': release_date,
                '制片国家/地区': country,
                '语言': language,
                '集数': episodes,
                '单集片长': runtime,
                'IMDb': imdb
            })
        genre_df = pd.DataFrame(genre_data)
        try:
            existing_genre_df = pd.read_excel(excel_path, sheet_name='类型信息')
        except FileNotFoundError:
            existing_genre_df = pd.DataFrame()
        if not mask.empty:
            existing_genre_df = existing_genre_df[~existing_genre_df['标题'].isin([title])]
        combined_genre_df = pd.concat([existing_genre_df, genre_df], ignore_index=True)
        combined_genre_df = pd.concat([existing_genre_df, genre_df], ignore_index=True)
        combined_genre_df.to_excel(writer, sheet_name='类型信息', index=False)


if __name__ == '__main__':
    print('请直接运行本脚本，在提示后输入豆瓣影视剧链接，不要在命令中混入链接。')
    excel_path = 'douban_info.xlsx'
    while True:
        douban_url = input('请输入豆瓣影视剧链接，输入 end 退出: ')
        if douban_url.lower() == 'end':
            break
        url_pattern = re.compile(r'^https?://')
        if url_pattern.match(douban_url):
            title, rating, director, actors, genre_str, release_date, country, language, episodes, runtime, aka, imdb = scrape_douban(douban_url)
            if title and rating:
                save_to_excel(title, rating, director, actors, genre_str, release_date, country, language, episodes, runtime, aka, imdb, excel_path)
                print('数据已保存到Excel文件。')
        else:
            print('输入的不是有效的 URL，请重新输入。')