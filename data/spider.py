import requests
import parsel

headers = {
    'cookie':'QN1=0001470030686aba53f80fa9; QN300=s%3Dbing; QN99=1504; qunar-assist={%22version%22:%2220211215173359.925%22%2C%22show%22:false%2C%22audio%22:false%2C%22speed%22:%22middle%22%2C%22zomm%22:1%2C%22cursor%22:false%2C%22pointer%22:false%2C%22bigtext%22:false%2C%22overead%22:false%2C%22readscreen%22:false%2C%22theme%22:%22default%22}; QN205=s%3Dbing; QN277=s%3Dbing; csrfToken=D8F2uoIXyL2BdzMhJ3ogJVHuLj3qLmrF; QN269=C2EC4141E23211EFAE6786097F35BB77; _i=DFiEuMsf3Zyw_R-6_xdcp7sZ-Lvw; QN601=25cb599d67c60eddad72ba714536093a; QN48=0000f3802f106aba54007518; quinn=a5d790c0c920f1a24ee23b2010f11c4647a30f0ecc277c046408c08fe1122e1e1aae1dbda56ac2c7511e5f805ab303fb; fid=be194843-ac1d-45cb-a0e5-b0e0a0b22219; _vi=WiJ-nv0lJqXZ0t6dM1piWzVW36Bj_eKy1mlnFUdYIVDJKmxTFctcUB_MSYcwyFy_VcOBDFS6WxmrPhoMev97UM5U275Dy9N8qHmCHdHluqV3fYo9T8Z5jzzF6o_uYQJtWWCW1vsK-7rrt42vNDggMAbwrQtJtQMLz9D1OXaWoUtM; QN271=7d7e432f-90d9-4925-9731-c3919e21fe08; QN267=388499819eb32a6ed; ariaDefaultTheme=undefined',
    'referer':'https://travel.qunar.com/',
    'user-agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36 Edg/132.0.0.0'
}
url = 'https://travel.qunar.com/travelbook/list.htm?page=1&order=hot_heat'
response = requests.get(url=url, headers=headers)
html_data = response.text
selector = parsel.Selector(html_data)
link_list = selector.css('.b_strategy_list .list_item .tit a::attr(href)').getall()
# https://travel.qunar.com/travelbook/note/7880100
for link in link_list:
    link = 'https://travel.qunar.com/travelbook/note/' + link.replace('/youji/', '')
    detail_html = requests.get(url=url, headers=headers).text
    detail_selector = parsel.Selector(detail_html)
    position = detail_selector.css('.b_crumb_cont *:nth-child(3)::text').get()
    title = detail_selector.css('.title.white::text').get()
    print(title)