from time import sleep

import requests
from lxml import etree
import re
import pandas as pd

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Cache-Control': 'no-cache',
    'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
}

baseUrl = "https://www.kkys1.com"
allList = []
regionList = []
typeList = []
languageList = []

def getHtml():
    global regionList, typeList, languageList

    headUrl = "/show/1-----4-"
    tailUrl = ".html"

    try:
        for j in range(1, 6):
            response = requests.get(baseUrl + headUrl+ str(j) + tailUrl, headers=headers)
            print(f"《开始处理第{j}页电影数据》")
            if response.status_code != 200:
                print("请求失败,状态码为：", response.status_code)
                print(f"第{j}页爬取报错！！！")
                return None

            html = etree.HTML(response.text)
            lists = html.xpath("//div[@class='module-box-inner']/div")

            typeTextList = html.xpath("//div[@class='filter-box fs-margin-section']/div[1]/div[2]/a/text()")
            regionTextList = html.xpath("//div[@class='filter-box fs-margin-section']/div[2]/div[2]/a/text()")
            LanguageTextList = html.xpath("//div[@class='filter-box fs-margin-section']/div[3]/div[2]/a/text()")
            regionList = regionTextList[1:-1]
            typeList = typeTextList[1:-1]
            languageList = LanguageTextList[1:-1]

            for i, div in enumerate(lists):
                if div is not None and i < len(lists):
                    print(f"\n正在处理第 {i + 1} 部电影...")
                    allList.append(get_detail(div))
                if i % 5 == 0:
                    sleep(0.5)
            print(allList)
    except Exception as e:
        print(f"爬取时出错：{e}")
        return None

def get_detail(div):
    divLink = div.xpath("./a/@href")[0]
    divScore = processing_chinese_characters(div.xpath("./a/div[1]/div[2]/div[1]/span/text()")[0])

    resource = requests.get(baseUrl + divLink, headers=headers)
    if resource.status_code != 200:
        print("请求失败,状态码为：", resource.status_code)
        print('请求地址：',baseUrl+divLink)
        return None

    html = etree.HTML(resource.text)
    detailDiv = html.xpath("//div[@class='detail-box fs-margin-section']/div")
    detailTitle = detailDiv[1].xpath("./div[1]/strong[2]/text()")[0].strip()
    detailText = detailDiv[1].xpath("./div[2]/a/text()")
    timeData = detailDiv[2].xpath("./div[5]/div[2]/text()")[0]
    detailTime = timeData if timeData and timeData != '未知' else detailText[0].strip()
    detailText = detailText[1:-1]
    detailRegion = ','.join(set(detailText) & set(regionList)) or '无'
    detailType = ','.join(set(detailText) & set(typeList)) or '无'
    detailLanguage = ','.join(set(detailText) & set(languageList)) or '无'
    detailP = detailDiv[2].xpath("./div/p/text()")[0].strip() or '无'
    detailDirector = ','.join(detailDiv[2].xpath("./div[3]/div[2]/a/text()")) or '无'
    detailActor = ','.join(detailDiv[2].xpath("./div[4]/div[2]/a/text()")) or '无'
    print(detailTime)

    detailObj = {}
    detailObj.setdefault('影名', detailTitle)
    detailObj.setdefault('导演', detailDirector)
    detailObj.setdefault('演员', detailActor)
    detailObj.setdefault('类型', detailType)
    detailObj.setdefault('语言', detailLanguage)
    detailObj.setdefault('地区', detailRegion)
    detailObj.setdefault('评分', divScore)
    detailObj.setdefault('上映时间', detailTime)
    detailObj.setdefault('简介', detailP)
    detailObj.setdefault('链接', baseUrl + divLink)

    print(detailObj)
    return detailObj


def processing_chinese_characters(string):
    number = re.findall(r'\d+\.?\d*', string)[0]
    return number

def saveScv():
    df = pd.DataFrame(allList)
    print()
    df.to_csv('C:\\Users\\86132\\PycharmProjects\\a.csv', index=False, encoding='utf-8-sig')

def main():
    getHtml()
    saveScv()

if __name__ == "__main__":
    main()