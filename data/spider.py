import random
import pandas as pd
import requests
import parsel
import html2text
import re
import time
from parsel import Selector

# 读取代理池CSV文件并转换为代理列表
def load_proxy_pool(file_path):
    # 读取CSV文件
    proxy_df = pd.read_csv(file_path)
    # 合并IP地址和端口，形成代理列表
    proxy_list = [
        f"http://{ip}:{port}"
        for ip, port in zip(proxy_df['IP Address'], proxy_df['Port Number'])
    ]
    return proxy_list

# 加载代理池
proxy_pool = load_proxy_pool('/Users/charon/Desktop/University/Python/travel_assistant/data/Proxy List.csv')

def clean_html_to_markdown(html: str) -> str:
    """
    清理 HTML，去除超链接、图片、颜文字，并转换为 Markdown 格式，同时修正 html2text 处理 Markdown 时的问题。

    :param html: HTML 字符串
    :return: 清理后的 Markdown 字符串
    """
    # 1. 解析 HTML
    selector = Selector(text=html)

    # 1.1 移除不需要的标签（如评论区等）
    for unwanted in selector.css("div.ops"):
        unwanted_root = unwanted.root
        if unwanted_root is not None:
            unwanted_root.drop_tree()  # 删除不需要的标签

    # 1.2 修正 h1~h6 标签的 Markdown 格式（避免 `#\n\n`）
    for level in range(1, 7):  # h1 ~ h6
        for tag in selector.css(f"h{level}"):
            tag_root = tag.root
            if tag_root is not None:
                # 获取纯文本（去除超链接）
                tag_text = "".join(tag.css("*::text").getall()).strip()
                # 替换原标签内容
                tag_root.drop_tree()
                # 添加修正后的 Markdown 标题格式
                html = html.replace(tag.get(), f"{'#' * level} {tag_text}\n")

    # 1.3 移除超链接
    for a_tag in selector.css("#ele-3812385-2 > div.bottom > div.e_img_schedule > div > dl:nth-child(7) > dd > div > p > a"):
        a_tag_root = a_tag.root
        if a_tag_root is not None:
            a_tag_root.drop_tree()

    # 2. 使用 html2text 转换 Markdown
    markdown_converter = html2text.HTML2Text()
    markdown_converter.ignore_links = True  # 忽略超链接
    markdown_converter.ignore_images = True  # 忽略图片
    text = markdown_converter.handle(html)

    # 3. 进一步清理 Markdown 文本
    # 3.1 修正 `html2text` 生成的错误格式
    text = re.sub(r"#\n\n", "# ", text)  # 修正标题格式
    text = re.sub(r"##\n\n", "## ", text)
    text = re.sub(r"###\n\n", "### ", text)
    text = re.sub(r"####\n\n", "#### ", text)
    text = re.sub(r"#####\n\n", "##### ", text)
    text = re.sub(r"######\n\n", "###### ", text)
    text = text.replace("#\n\n", "# ")
    text = text.replace("\\.", ".")
    text = text.replace(".\n", ". ")
    text = text.replace("< br/>", "\n")
    text = text.replace("tr-\n", "tr-")
    text = text.replace("查看全部 __", "")

    # 3.2 处理多余换行符
    text = text.replace("\\.", ".")
    text = text.replace(".\n", ". ")
    text = text.replace("tr-\n", "tr-")


    # 3.3 处理 Markdown 特殊符号，防止格式错误
    text = text.replace("~~", "~").replace("**", "").replace("``", "`")

    return text.strip()

def FetchUrl(url, headers):
    # # 随机选择一个代理
    # proxy = {
    #     "http": random.choice(proxy_pool),
    #     "https": random.choice(proxy_pool)
    # }
    r = requests.get(url, headers=headers, timeout=5)
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text

def SaveMarkdownFile(title, text):
    if title is None:
        print("错误：title 变量为 None，无法进行字符串替换")
        return
    title = title.replace("\\", "")
    title = title.replace("/", "")
    title = title.replace("\"", "”")
    title = title.replace("\'", "’")
    title = title.replace("<", "《")
    title = title.replace(">", "》")
    title = title.replace("|", "&")
    title = title.replace(":", "：")
    title = title.replace("*", "x")
    title = title.replace("?", "？")
    with open("/Users/charon/Desktop/University/Python/travel_assistant/data/raw/Markdown_2025.2.25/" + title + ".md", 'w', encoding='utf-8') as f:
        f.write(text)

def SaveCsvFile(filepath, info):
    dataframe = pd.DataFrame(info)
    dataframe.to_csv(filepath, encoding='utf_8_sig', mode='a', index=False, sep=',', header=False)

def wait():
    t = random.randint(3, 5)
    print("wait -- ", str(t), "s")
    time.sleep(t)

def GetContent(html):
    selector = parsel.Selector(html)
    link_list = selector.css('.b_strategy_list .list_item .tit a::attr(href)').getall()
    head = [["位置", "链接", "标题", "出发日期", "天数", "花费（人均）", "同行人", "玩法"]]
    filepath = '/Users/charon/Desktop/University/Python/travel_assistant/data/raw/csv/info_2025.2.25.csv'
    SaveCsvFile(filepath, head)
    flag = 1
    for link in link_list:
        link = 'https://travel.qunar.com/travelbook/note/' + link.replace('/youji/', '')
        detail_html = requests.get(url=link, headers=headers).text
        detail_selector = parsel.Selector(detail_html)
        content = detail_selector.css('#tpl_1')
        content_html = "\n".join(content.getall())
        text = clean_html_to_markdown(content_html)
        title = detail_selector.css('#booktitle::text').get()
        SaveMarkdownFile(title, text)
        position = detail_selector.css('.b_crumb_cont *:nth-child(3)::text').get()
        title = detail_selector.css('#booktitle::text').get()
        date = detail_selector.css('#js_mainleft > div.b_foreword > ul > li.f_item.when > p > span.data::text').get()
        days = detail_selector.css('#js_mainleft > div.b_foreword > ul > li.f_item.howlong > p > span.data::text').get()
        cost = detail_selector.css('#js_mainleft > div.b_foreword > ul > li.f_item.howmuch > p > span.data::text').get()
        partner = detail_selector.css('#js_mainleft > div.b_foreword > ul > li.f_item.who > p > span.data::text').get()
        play_list = detail_selector.css('#js_mainleft > div.b_foreword > ul > li.f_item.how > p > span.data > span::text').getall()
        play = '、'.join(play_list)
        book = [[position, link, title, date, days, cost, partner, play]]
        SaveCsvFile(filepath, book)
        print(str(flag) + str(title))
        flag = flag + 1
        wait()

headers = {
    'cookie': 'QN1=0001470030686aba53f80fa9; QN300=s%3Dbing; QN99=1504; QN269=C2EC4141E23211EFAE6786097F35BB77; _i=DFiEuMsf3Zyw_R-6_xdcp7sZ-Lvw; QN601=25cb599d67c60eddad72ba714536093a; QN48=0000f3802f106aba54007518; quinn=a5d790c0c920f1a24ee23b2010f11c4647a30f0ecc277c046408c08fe1122e1e1aae1dbda56ac2c7511e5f805ab303fb; fid=be194843-ac1d-45cb-a0e5-b0e0a0b22219; QN205=s%3Dbing; qunar-assist={%22version%22:%2220211215173359.925%22%2C%22show%22:false%2C%22audio%22:false%2C%22speed%22:%22middle%22%2C%22zomm%22:1%2C%22cursor%22:false%2C%22pointer%22:false%2C%22bigtext%22:false%2C%22overead%22:false%2C%22readscreen%22:false%2C%22theme%22:%22default%22}; QN277=s%3Dbing; csrfToken=8HDYamSnYLHYVkKsoHFnjkmWk3DqB36r; _vi=zrm_j3_-wsQV88HKIhGB1rNmvvVHAxfuNPMM_WeV6ecZyweFo934pvgiTKJt32N4Hd4uKZA-z-3NtROU4VGmNTF0tTkjf5qXyx8HJxpISsDCAkFwQL_6j3Mts4jsd_QNyZkx_TJIkm7fz_cjru15a5FXU0qY4crxuiTz9GVa0uXl; RT=s=1740442029132&r=https%3A%2F%2Fflight.qunar.com%2F; QN267=3884998197f91a1a0; ariaDefaultTheme=undefined; QN271=c264f427-d09d-4b0c-af73-b4c36b100a8a',
    'referer':'https://travel.qunar.com/',
    'user-agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36 Edg/133.0.0.0'
}
for page in range(165, 201):
    print("正在爬取第" + str(page) + "页")
    url = 'https://travel.qunar.com/travelbook/list.htm?page=' + str(page) + '&order=hot_heat'
    print(url)
    html_data = FetchUrl(url, headers)
    GetContent(html_data)

print("爬虫完成")
