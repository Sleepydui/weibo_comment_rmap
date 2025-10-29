 #by https://blog.csdn.net/HandsomeFishman

import requests
from urllib.parse import urlencode
import json
import random
import os
import re
import time
import random
import datetime

from queue import Queue


        
# def removeHyperlinks(text):
#   return re.sub(r'<[Aa]\s+(.*?\s+)*?href\s*=\s*().+?\2(\s+.*?\s*)*?>.+?</[Aa]>', '', text, flags=re.MULTILINE)

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


 
def base62_encode(num, alphabet=ALPHABET):
    """Encode a number in Base X
 
    `num`: The number to encode
    `alphabet`: The alphabet to use for encoding
    """
    if (num == 0):
        return alphabet[0]
    arr = []
    base = len(alphabet)
    while num:
        rem = num % base
        num = num // base
        arr.append(alphabet[rem])
    arr.reverse()
    return ''.join(arr)
 
def base62_decode(string, alphabet=ALPHABET):
    """Decode a Base X encoded string into the number
 
    Arguments:
    - `string`: The encoded string
    - `alphabet`: The alphabet to use for encoding
    """
    base = len(alphabet)
    strlen = len(string)
    num = 0
 
    idx = 0
    for char in string:
        power = (strlen - (idx + 1))
        num += alphabet.index(char) * (base ** power)
        idx += 1
 
    return num

def mid_to_url(midint):

    # >>> mid_to_url(3501756485200075)
    # 'z0JH2lOMb'
    # >>> mid_to_url(3501703397689247)
    # 'z0Ijpwgk7'
    # >>> mid_to_url(3501701648871479)
    # 'z0IgABdSn'
    # >>> mid_to_url(3500330408906190)
    # 'z08AUBmUe'
    # >>> mid_to_url(3500247231472384)
    # 'z06qL6b28'
    
    midint = str(midint)[::-1]
    size = len(midint) / 7 if len(midint) % 7 == 0 else len(midint) / 7 + 1
    result = []

    for i in range(int(size)):
        s = midint[i * 7: (i + 1) * 7][::-1]
        s = base62_encode(int(s))
        s_len = len(s)
        if i < size - 1 and len(s) < 4:
            s = '0' * (4 - s_len) + s
        result.append(s)
    result.reverse()
    return ''.join(result)

def url_to_mid(url):

    # >> url_to_mid('z0JH2lOMb')
    # 3501756485200075L
    # >> url_to_mid('z0Ijpwgk7')
    # 3501703397689247L
    # >> url_to_mid('z0IgABdSn')
    # 3501701648871479L
    # >> url_to_mid('z08AUBmUe')
    # 3500330408906190L
    # >> url_to_mid('z06qL6b28')
    # 3500247231472384L

    url = str(url)[::-1]
    size = len(url) / 4 if len(url) % 4 == 0 else len(url) / 4 + 1
    result = []
    for i in range(int(size)):
        s = url[i * 4: (i + 1) * 4][::-1]
        s = str(base62_decode(str(s)))
        s_len = len(s)
        if i < size - 1 and s_len < 7:
            s = (7 - s_len) * '0' + s
        result.append(s)
    result.reverse()
    return str(int(''.join(result)))

def clean(weibos):
  # weibo 去重，a -> b ->c
  # c 先在a里面加入了，然后又在b里面加入了
  midset = set()
  index = len(weibos) - 1
  new_weibos = []
  while index >= 0:
    if not weibos[index]['mid'] in midset:
      midset.add(weibos[index]['mid'])
      new_weibos.append(weibos[index])
    index = index - 1
  return new_weibos

def formatTime(timeStr):
  GMT_FORMAT = "%a %b %d %H:%M:%S +0800 %Y"
  timeArray = datetime.datetime.strptime(timeStr, GMT_FORMAT)
  return timeArray.strftime("%Y-%m-%d %H:%M:%S")

        
def removeHyperlinks(text):
  return re.sub(r'<[Aa]\s+(.*?\s+)*?href\s*=\s*().+?\2(\s+.*?\s*)*?>.+?</[Aa]>', '', text, flags=re.MULTILINE)



# 带爬取的微博信息
# 
def getLongText(mid, headers):
  # https://m.weibo.cn/statuses/extend?id=4691485537075240
  
  text_url = "https://weibo.com/ajax/statuses/longtext?id=" + mid
  try:
    response = requests.get(url = text_url, headers = headers)
    if response.status_code == 200:
      return response.json().get('data').get('longTextContent')
  except requests.ConnectionError as e:
    print('错误', e.args)
  return None


def getWeibo(mid, headers):
  url = "https://weibo.com/ajax/statuses/show?id=" + mid
  try:
    response = requests.get(url = url, headers = headers)
    # print(response.json())
    if response.status_code == 200:
      mblog = response.json()
      weibo = {}
      weibo['time'] = formatTime(mblog.get('created_at'))
      weibo['text'] = mblog.get('text_raw')
      weibo['mid'] = mblog.get('mid')
      weibo['uid'] = mblog.get('user').get('id')
      weibo['name'] = mblog.get('user').get('screen_name')

      if mblog.get('isLongText'):
        long_text = getLongText(mid, headers)
        if long_text is not None:
          weibo['text'] = removeHyperlinks(long_text)


      weibo['reposts_count'] = mblog.get('reposts_count')
      weibo['comments_count'] = mblog.get('comments_count')
      weibo['attitudes_count'] = mblog.get('attitudes_count')

      return weibo
    else:
      print(response.status_code, response.content)
  except Exception as e:
    print('错误', e)

  return None

def get_page(params, headers):
  url = "https://weibo.com/ajax/statuses/repostTimeline?" + urlencode(params)
  try:
    response = requests.get(url = url, headers = headers, timeout = 10)
    # print(response.json())
    if response.status_code == 200:
      data = response.json()
      return data
    else:
      print(response.status_code, response.content)
  except Exception as e:
    print('错误', e)

  return None



def parse_data(data, pid):
  
  if data is None:
    return None, []
  max_page = data.get('max_page')
  lists = data.get('data')
  weibos = []
  for mblog in lists:
    if mblog:
      weibo = {}
      weibo['time'] = formatTime(mblog.get('created_at'))
      weibo['text'] = mblog.get('text_raw')
      weibo['mid'] = mblog.get('mid')
      weibo['uid'] = str(mblog.get('user').get('id'))
      weibo['name'] = mblog.get('user').get('screen_name')
      weibo['pid'] = pid 

      # if 'retweeted_status' in mblog:
      #   weibo['pid'] = mblog.get('retweeted_status').get('mid') 这里的mid保存的还是原始根的id
      #   

      weibo['reposts_count'] = mblog.get('reposts_count')
      weibo['comments_count'] = mblog.get('comments_count')
      weibo['attitudes_count'] = mblog.get('attitudes_count')

      if weibo['reposts_count'] > 0:
        seeds.put([weibo['uid'], weibo['mid']])

      # 也可以获取图片
      weibos.append(weibo)
      # weibos.append(mblog)

  return max_page, weibos

def get_repost(uid, mid):
  global all_weibos
  global headers

  max_page = -1

  print('https://weibo.com/' + uid + '/' + mid_to_url(mid))

  i = 1
  while True:
    
    if max_page is None or  (max_page > 0 and i > max_page):
      break

    params = {
      'id': mid,
      'page': i,
      'moduleID': 'feed'
    }

   
    return_max_page, new_weibos = parse_data(get_page(params, headers), mid)

    if max_page < 0 and return_max_page > 0:
      max_page = return_max_page

    time.sleep(random.randint(1, 20) / 10)
    all_weibos = all_weibos + new_weibos
    print('page ', i, 'weibos', len(new_weibos))
    print('all_weibos', len(all_weibos))

    i = i + 1


weibo_link = 'https://weibo.com/2656274875/L5Zd58WSt'

weibo_url = weibo_link.split('/')[-1]

weibo_mid = url_to_mid(weibo_url)
weibo_uid = weibo_link.split('/')[-2]
# wid2 = 'KCrA8qLXN'



outputFolder = 'data'
if not os.path.exists(outputFolder):
  os.mkdir(outputFolder)


headers = {
        "host": "weibo.com",
        "referer": 'https://weibo.com/' + weibo_uid + '/' + weibo_url,
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/93.0.4577.82 Safari/537.36",
        "X-Requested-With": "XMLHttpRequest",
        # "Connection": "keep-alive",
        "cookie": "SINAGLOBAL=7987140213946.333.1605197641875; ULV=1634042457745:13:1:1:9576227501281.14.1634042457599:1629965688140; UOR=www.baidu.com,open.weibo.com,graph.qq.com; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W52RrXUDmguX9ziQ3WqVIvK5JpX5KMhUgL.Foz0So.p1Kq0eo22dJLoIERLxKqL1h.L12zLxKqL1-eLB.2LxKML1KBLBKnLxKqL1hnLBoMEe0q4eK.ce0zp; ALF=1670984896; SSOLoginState=1639448897; SCF=At0UCYTaVqZdpgptq7SljVF9oPcWVnVo1vpzYbKpbsYdUhWfJo4ebQkmKG13djiO1EvkNNlBxc28AOu3NyNla7Q.; SUB=_2A25MvHESDeRhGeRN7VsQ-SjPyT2IHXVvyOXarDV8PUNbmtAKLVjWkW9NU5xMaaFQMY6v_Ea76IKUbqFDW63CQcuF; XSRF-TOKEN=PmuMolp20oh352q43nj9LcJX; WBPSESS=oaqfGpuBr7-UtSFsCHFHSt5RxL-hYYU20puv2cqW1qVBK96zsIx7SS3-E5l8Mt_rOXUxi71lSsdyfYHpgM98bw3_gJkws4d95T9eniXCEHgn6ZFOmXqgr_8MNFTEl2ZvTqfac5MrTHtBjPjeTYGtEA=="
}

all_weibos = []
all_weibos.append(getWeibo(weibo_mid, headers))

seeds = Queue()
seeds.put([weibo_uid, weibo_mid])

while not seeds.empty():
  a = seeds.get()
  print(a)
  get_repost(a[0], a[1])



final_weibos = clean(all_weibos)
# 
def timeSort(ele):
  return ele['time']

final_weibos.sort(key = timeSort)

print('final_weibos', len(final_weibos))

outputFileName = outputFolder + '/' + str(len(final_weibos)) + '.json'
outputFile = open(outputFileName, "w")
json.dump(final_weibos, outputFile, ensure_ascii=False)
outputFile.close()





# get_url = "https://m.weibo.cn/api/container/getIndex?type=uid&value=2803301701&containerid=1076032803301701&page=3"
