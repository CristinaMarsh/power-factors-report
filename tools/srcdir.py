import re
def text(x): return re.sub('<[^>]+>','',x)
def parse_src(fid, html):
    t = text(html).strip()
    t = re.sub(r'\s+', ' ', t)
    name = re.split(r'[（(；;。，]', t, 1)[0].strip()
    urls = re.findall(r'https?://[^\s）)，,；;<"]+', t)
    low = t.lower()
    if re.search(r'免注册|免 ?api ?key|免 ?key|无需注册|无需 ?key|不需要 ?key|no key', t, re.I):
        access = '免注册'
    elif re.search(r'免费注册|注册.{0,8}(key|token|令牌|账号)|api ?key|token|令牌|subscription key', t, re.I):
        access = '免费注册取 key'
    else:
        access = '公开网页/文件'
    if re.search(r'商业源|付费|订阅费|起价|/月|EUR/月|S\$[\d,.]+/月', t) and not re.search(r'免费', t.split('商业')[0] if '商业' in t else t):
        cost = '商业'
    elif re.search(r'商业源|付费|起价', t):
        cost = '免费（另有商业替代）'
    else:
        cost = '免费' if '免费' in t else '未注明'
    freq = ''
    m = re.search(r'([^；;。，,]{0,24}(更新|刷新|发布)[^；;。，,]{0,16})', t)
    if m: freq = m.group(1).strip()
    hist = ''
    m = re.search(r'(历史[^；;。]{0,40}?(回溯|起|至|保留)[^；;。]{0,30})', t)
    if m: hist = m.group(1).strip()
    lic = ''
    m = re.search(r'([^；;。]{0,10}(许可|条款|Licen[cs]e|授权|再分发|署名)[^；;。]{0,60})', t)
    if m: lic = m.group(1).strip()
    return dict(fid=fid, name=name, urls=urls, access=access, cost=cost, freq=freq, hist=hist, lic=lic, raw=t)
