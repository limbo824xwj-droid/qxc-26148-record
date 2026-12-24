# -*- coding: utf-8 -*-
"""核对第 26148 期 8 注：从体彩官网接口取开奖号，逐注算命中与奖级。"""
import json
import os
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
URL = ("https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry"
       "?gameNo=04&provinceId=0&pageSize=100&isVerify=1&pageNo=1")
HEADERS = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.sporttery.cn/"}


def prize_name(hf, hb):
    """新规 6+1 的奖级判定，返回 (奖级, 固定奖金或 None)。"""
    if hf == 6 and hb:
        return "一等奖", 5000000
    if hf == 6:
        return "二等奖", None
    if hf == 5 and hb:
        return "三等奖", 3000
    if hf == 5 or (hf == 4 and hb):
        return "四等奖", 500
    if hf == 4 or (hf == 3 and hb):
        return "五等奖", 30
    if hf == 3 or (hf == 2 and hb) or (hf == 1 and hb) or hb:
        return "六等奖", 5
    return "未中奖", 0


def main():
    rec = json.load(open(os.path.join(HERE, "tickets_26148.json"), encoding="utf-8"))
    issue = rec["issue"]
    req = urllib.request.Request(URL, headers=HEADERS)
    data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    row = next((x for x in data["value"]["list"] if x["lotteryDrawNum"] == issue), None)
    if row is None:
        print(f"第 {issue} 期尚未开奖（接口里还没有这期），开奖后再运行。")
        return
    parts = row["lotteryDrawResult"].split()
    draw_front, draw_back = "".join(parts[:6]), parts[6]
    print(f"第 {issue} 期 {row['lotteryDrawTime']} 开奖：{' '.join(draw_front)} + {draw_back}")
    total = 0
    for t in rec["tickets"]:
        hf = sum(a == b for a, b in zip(t["front"], draw_front))
        hb = t["back"] == draw_back
        name, amount = prize_name(hf, hb)
        total += amount or 0
        print(f"  {t['slip']}{t['line']}  {t['front']}+{t['back']}  命中 {hf}+{int(hb)}  {name}"
              + (f" ¥{amount}" if amount else ""))
    print(f"8 注投入 {rec['cost_yuan']} 元，固定奖金合计 ¥{total}（二等奖为浮动奖金）")


if __name__ == "__main__":
    main()
