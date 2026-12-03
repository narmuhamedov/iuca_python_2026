import requests
from bs4 import BeautifulSoup as BS

URL = 'https://www.iuca.kg/copy-of-academic-programs-news/ma-ped'
HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def get_html(url, params=None):
    return requests.get(url, headers=HEADERS, params=params)

def get_data(html):
    bs = BS(html, features='html.parser')
    # Ищем все заголовки h5 с классом шрифта Wix напрямую
    items = bs.find_all('h5', class_='font_5')
    iuca_list = []
    
    for item in items:
        title = item.get_text(strip=True)
        # Добавляем только непустые заголовки
        if title:
            iuca_list.append({
                'title': title,
            })
    return iuca_list

def parsing_iuca():
    response = get_html(URL)
    if response.status_code == 200:
        return get_data(response.text)
    else:
        raise Exception(f'Ошибка парсинга! Код: {response.status_code}')

if __name__ == '__main__':
    print(parsing_iuca())
