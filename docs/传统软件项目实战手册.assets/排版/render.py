#!/usr/bin/env python3
"""从同目录项目的三篇 Markdown 重建阅读稿。使用 Python 3.10+ 与 Pandoc 3。"""
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
from urllib.parse import quote,unquote
import hashlib,subprocess,re,sys,base64
D=Path(__file__).resolve().parent
A=D.parent
M=A.parent/'传统软件项目实战手册.md'
files=[M,A/'案例材料.md',A/'项目卡.md']
navtitles=['使用方法与路线','原始需求','分析与取舍','产品稿与规格','架构与任务','用例与测试账本','第一版开发','规则变更','软件测试','数据升级与对账','核验与验收','上线准备','分批开放试点','异常止损与复盘','全量放量与交接','首月运营复盘','按规模换技能','亲手试一试','换成我的项目']
groups={0:'开始',1:'需求与方案',6:'开发与验证',11:'发布与运营',16:'随手查'}
def rewrite_md_links(root, p):
    for a in root.iter('a'):
        href = a.get('href', '')
        if not href or href.startswith(('http://', 'https://', '#', 'mailto:', 'tel:')):
            continue
        path_part, sep, frag = href.partition('#')
        if path_part.endswith('.md'):
            target = (p.parent / unquote(path_part)).resolve()
            if target.with_suffix('.html').exists() or target in files:
                a.set('href', path_part[:-3] + '.html' + (sep + frag if sep else ''))
def imgdata(p):
    return 'data:image/svg+xml;base64,'+base64.b64encode(p.read_bytes()).decode()
def txt(e):
    return ''.join(e.itertext()).strip()
def html(e):
    return ET.tostring(e,encoding='unicode',method='html').replace('</source>','')
def make(p):
    main=p==M
    # GitHub 以 HTML 锚点跳转。离线版将同一标识交给 Pandoc 生成章节目录。
    markdown = re.sub(r'^(#+ .+?) <a id="([a-zA-Z0-9_-]+)"></a>$',
                      r'\1 {#\2}', p.read_text(encoding="utf-8"), flags=re.M)
    body=subprocess.check_output(['pandoc','-f','markdown-smart-raw_html-raw_tex','--section-divs','--wrap=none','--syntax-highlighting=none','-t','html5'],input=markdown,text=True)
    root=ET.fromstring('<main>'+body+'</main>')[0]
    rewrite_md_links(root, p)
    head=txt(root[0]);lead=html(root[1]); nav=[];links='';parts=[]
    if main:
        assert root[2].tag=='p'
        links='<div class="shortcuts">'+html(root[2])+'</div>'
    for t in root.iter('table'):
        for col in t.findall('colgroup'):t.remove(col)
        labels=[txt(x) for x in t.findall('thead/tr/th')]
        t.set('class','c'+str(len(labels)))
        for row in t.findall('tbody/tr'):
            assert len(row)==len(labels)
            for label,cell in zip(labels,row):cell.set('data-label',label)
    for f in root.iter('figure'):
        im=f.find('img')
        alt=im.get('alt','')
        assert alt
        loc=p.parent/unquote(im.get('src'));f.remove(im)
        picture=ET.Element('picture')
        small=loc.with_name(loc.stem+'-small.svg')
        ET.SubElement(picture,'source',{'media':'(max-width: 725px)','srcset':imgdata(small)})
        ET.SubElement(picture,'img',{'alt':alt,'src':imgdata(loc)})
        f.insert(0,picture)
    for e in root.iter('section'):
        if e.find('h3') is not None:
            h=txt(e.find('h3'))
            typ='daily' if h.startswith('日常开发 ·') else 'sdd' if h.startswith('SDD ·') else ''
            if typ:
                e.set('data-mode',typ);e.set('class','level3 lane')
    n=0
    for e in root.iter('blockquote'):
        n+=1
        key=e.find('.//code')
        if key is not None and txt(key).startswith('$proj-'):e.set('data-key',txt(key)[1:])
        e.set('id',f'call-{n:02d}')
    sections=root.findall('section')
    if main:assert len(sections)==len(navtitles)
    for i,s in enumerate(sections):
        title=s.find('h2')
        if main:
            if i in groups:nav.append('<div class="group">'+groups[i]+'</div>')
            label=navtitles[i];num=f'{i:02d}' if i<16 else 'ABC'[i-16]
            if 1<=i<=15:
                s.set('data-step',num)
                assert title.text.startswith(num)
                title.text=title.text[2:].strip()
                chip=ET.Element('span',{'class':'num'});chip.text=num
                chip.tail=title.text;title.text=None;title.insert(0,chip)
            if i<len(sections)-1:
                nextlink=ET.SubElement(s,'a',{'class':'next','href':'#'+sections[i+1].get('id')})
                nextlink.text='下一节　'+navtitles[i+1]+'　→'
        else:label=txt(title);num=str(i+1).zfill(2)
        nav.append(f'<a href="#{quote(s.get("id"))}"><b>{num}</b>{escape(label)}</a>')
        parts.append(html(s))
    mode='''<div id="routes" role="group" aria-label="阅读路线"><button data-view="daily">日常开发</button><button data-view="sdd">SDD</button><button data-view="all" aria-pressed="true">对照阅读</button></div>''' if main else ''
    nav=(''.join(nav))
    brand='传统软件项目实战手册' if main else '返回实战手册'
    dest='#top' if main else '../'+quote(M.with_suffix('.html').name)
    search='<button id="find" type="button">查技能</button>' if main else ''
    kicker='多门店调拨　/　15 个阶段　·　35 项技能' if main else '配套材料　/　'+ ('虚构案例' if '案例' in p.name else '复用模板')
    css=(D/'style.css').read_text()
    js=(D/'reader.js').read_text()
    page=f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(head)}</title><style>{css}</style></head><body id="top">
<header><div class="bar">
<a class="brand" href="{dest}"><svg aria-hidden="true" width="31" height="31" viewBox="0 0 32 32"><rect width="32" height="32" rx="9" fill="#132d40"/><path d="M8 8h5l5 8h6M8 24h5l5-8" stroke="#d1f3df" fill="none" stroke-width="2.4"/><circle cx="24" cy="16" r="2.4" fill="#e9b15c"/></svg><span>{brand}</span></a>
<button id="menu" aria-controls="rail" aria-expanded="false">目录</button>
{mode}<div class="tools">{search}<a href="{quote(p.name)}">Markdown<span> 源稿</span></a></div></div></header>
<div id="wrap"><aside id="rail"><nav aria-label="章节">{nav}</nav></aside>
<main><div class="intro"><div class="kicker">{kicker}</div><h1>{escape(head)}</h1>{lead}{links}</div>
{''.join(parts)}
<footer><a href="#top">回到开头 ↑</a><a href="{quote(p.name)}">Markdown 源稿</a></footer></main></div>
<dialog id="picker" aria-labelledby="pick-title"><form method="dialog"><button aria-label="关闭">×</button></form><h2 id="pick-title">按技能查找示例</h2>
<input type="search" id="term" aria-label="技能或任务" placeholder="输入技能名或任务，如「短收」「回退」"><p id="count" role="status"></p><div id="hits"></div></dialog>
<script>{js}</script></body></html>
'''
    return page+'<!-- 本地阅读稿 '+hashlib.sha256(page.encode()).hexdigest()+' -->\n'
def main():
    bundle={p.with_suffix('.html'):make(p).encode() for p in files}
    for dest,content in bundle.items():
        if '--check' in sys.argv:
            if not dest.exists() or dest.read_bytes()!=content:sys.exit('不同步　'+dest.name)
        elif dest.exists():
            prev=dest.read_bytes().decode()
            original,flag,tail=prev.rpartition('<!-- 本地阅读稿 ')
            if not flag or not tail.startswith(hashlib.sha256(original.encode()).hexdigest()+' -->'):
                sys.exit('已保留手工修改的阅读稿，请另存后再生成　'+dest.name)
    for dest,content in bundle.items():
        if '--check' not in sys.argv:dest.write_bytes(content)
        print(dest.name,'同版')
if __name__=='__main__':main()
