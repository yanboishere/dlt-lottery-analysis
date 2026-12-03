"""从中国体育彩票官网接口下载超级大乐透全部历史开奖数据。

用法:
    python scripts/fetch_data.py            # 下载到 data/raw/，并生成 data/dlt_draws.csv
    python scripts/fetch_data.py --csv-only # 不联网，只用已有的 data/raw/*.json 重新生成 CSV

接口: https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry
gameNo=85 为超级大乐透。接口有防爬校验，需带浏览器 User-Agent 与 Referer。
"""
import csv
import glob
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data', 'raw')
CSV = os.path.join(ROOT, 'data', 'dlt_draws.csv')
API = ('https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry'
       '?gameNo=85&provinceId=0&pageSize=100&isVerify=1&pageNo={page}')
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120 Safari/537.36',
    'Referer': 'https://static.sporttery.cn/',
    'Accept': 'application/json',
}


def get(page):
    req = urllib.request.Request(API.format(page=page), headers=HEADERS)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
            data = json.loads(body)
            if not data.get('success'):
                raise RuntimeError(data.get('errorMessage'))
            return data
        except Exception as e:  # 网络抖动或被限流时重试
            if attempt == 3:
                raise SystemExit(f'第 {page} 页下载失败: {e}')
            time.sleep(2 * (attempt + 1))


def fetch():
    os.makedirs(RAW, exist_ok=True)
    first = get(1)
    pages, total = first['value']['pages'], first['value']['total']
    print(f'共 {total} 期，{pages} 页')
    json.dump(first, open(os.path.join(RAW, 'p1.json'), 'w'), ensure_ascii=False)
    for p in range(2, pages + 1):
        json.dump(get(p), open(os.path.join(RAW, f'p{p}.json'), 'w'), ensure_ascii=False)
        print(f'  第 {p}/{pages} 页', end='\r')
        time.sleep(0.5)
    print()


def num(s):
    s = (s or '').replace(',', '').strip()
    return s if s.replace('.', '', 1).isdigit() else ''


def build_csv():
    rows = []
    for f in glob.glob(os.path.join(RAW, 'p*.json')):
        rows += json.load(open(f))['value']['list']
    rows = {r['lotteryDrawNum']: r for r in rows}.values()
    rows = sorted(rows, key=lambda r: (r['lotteryDrawTime'], r['lotteryDrawNum']))
    with open(CSV, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['期号', '开奖日期', '前1', '前2', '前3', '前4', '前5', '后1', '后2', '出球顺序',
                    '销售额', '一等奖注数', '一等奖单注奖金', '二等奖注数', '二等奖单注奖金', '奖池余额'])
        for r in rows:
            n = r['lotteryDrawResult'].split()
            prize = {p['prizeLevel'].strip(): p for p in r.get('prizeLevelList') or []}
            p1, p2 = prize.get('一等奖', {}), prize.get('二等奖', {})
            u = (r.get('lotteryUnsortDrawresult') or '').split()
            w.writerow([r['lotteryDrawNum'], r['lotteryDrawTime'], *n[:7],
                        ' '.join(u) if len(u) == 7 and all(x.isdigit() for x in u) else '',
                        num(r.get('totalSaleAmount')), num(p1.get('stakeCount')), num(p1.get('stakeAmount')),
                        num(p2.get('stakeCount')), num(p2.get('stakeAmount')), num(r.get('poolBalanceAfterdraw'))])
    print(f'已写入 {CSV}（{len(rows)} 期）')


if __name__ == '__main__':
    if '--csv-only' not in sys.argv:
        fetch()
    build_csv()
