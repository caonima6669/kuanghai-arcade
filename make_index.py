#!/usr/bin/env python3
# 把 page_oro2_src.html（外链素材版）转成素材本地化版 index.html
import re, sys

SRC = '/home/user/Doubao/chats/85227972439554/page_oro2_src.html'
DST = '/home/user/kuanghai-arcade/index.html'

s = open(SRC, encoding='utf-8').read()
orig_len = len(s)

# 1) 删掉已失效的外部字体样式表链接
s = s.replace('<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Serif+SC:wght@500;600;700;900&display=swap">',
              '<!-- 字体：已移除失效的外部字体链接，改用系统衬线字体（Songti SC / SimSun） -->')

# 2) 背景图
old_bg = 'url("https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/XNbobxhOsou3hmxVtgbcmqlQnSd")'
assert old_bg in s
s = s.replace(old_bg, 'url("assets/bg.jpg")')

# 3) 14 张海报
POSTERS = {
    'VnEFbmB5uoACSlxWv4AcHXk1ntd': 'kof97',
    'M19kb2ttFo8mkVxnlKsc09l0nPb': 'mslug2',
    'SVqdb9xkyof5EFxI8B8cctf7nPc': 'mslugx',
    'GozGbi6ztoWIlYxs57mcPFjWnkb': 'mslug3',
    'I4UNbBfDfoBIROxFZoCcWYYUn2e': 'dino',
    'K1wvbmn4foHTk4xocjXcvXL7nje': 'punisher',
    'WelUb8HO7ofR7LxukOrc0XItndg': 'kov',
    'EnAxbafZ2oz0iGxEumjcoVMXnXc': 'wof',
    'GhEmbPdFEoWq8rxK6EEcFWJbnuh': 'orlegend',
    'NcFkbhRDMoZe7kxYyHZc8QJDnZd': 'doubledr',
    'MStnbf1d7oxqcSx6EAzcvlRqnEb': 'sf2',
    'AwufbSsYGoZtF8xqd9wcwy28ngP': 'sfa',
    'Gmm3bywQuo0lmTxquyLckDlEnjc': 'pfight',
}
prefix = 'https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/'
for mid, key in POSTERS.items():
    old = prefix + mid
    assert old in s, mid
    s = s.replace(old, 'assets/posters/%s.jpg' % key)
assert 'https://aka.doubaocdn.com/l/fBdHpG7yKS' in s
s = s.replace('https://aka.doubaocdn.com/l/fBdHpG7yKS', 'assets/posters/captcomm.jpg')
# 第 15 款：威虎战机（varth）海报
assert 'https://aka.doubaocdn.com/s/SLBOsc7GVn' in s
s = s.replace('https://aka.doubaocdn.com/s/SLBOsc7GVn', 'assets/posters/varth.jpg')

# 4) DATA / MEDIA / BIOS
s = s.replace("var DATA = 'https://cdn.emulatorjs.org/latest/data/';", "var DATA = 'assets/ejs/';   // 本地内核（EmulatorJS fbneo 核心已随仓库分发）")
s = s.replace("  var MEDIA = 'https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/';\n", "")
s = s.replace("var BIOS = { url: MEDIA + 'Ufu4biELuoaogwxgR4zcSzuln4c', name: 'neogeo.zip', bytes: 953500 };",
              "var BIOS = { url: 'assets/bios/neogeo.zip', name: 'neogeo.zip', bytes: 953500 };")
s = s.replace("var BIOS_PGM = { url: 'https://aka.doubaocdn.com/s/edGDpsAPbu', name: 'pgm.zip', bytes: 2190114 };",
              "var BIOS_PGM = { url: 'assets/bios/pgm.zip', name: 'pgm.zip', bytes: 2190114 };")

# 5) 14 个 ROM：>25MiB 的 3 个在 CF Pages 上会超单文件上限 → 分片存放，页面里按分片顺序拉取再拼回一个 File
BIG = {
    'kof97pls.zip': 2,   # 28,977,362
    'mslugx.zip': 2,     # 28,493,636
    'mslug3.zip': 4,     # 80,456,826
}
ROM_OLD = {
    'kovytzy.zip':  "rom: 'https://aka.doubaocdn.com/s/trnVtiKONj'",
    'orlegend.zip': "rom: 'https://aka.doubaocdn.com/s/MbhFE45lpI'",
    'kof97pls.zip': "rom:'https://aka.doubaocdn.com/s/BbWoU7NFs3'",
    'mslug2.zip':   "rom: MEDIA + 'R1S5b9q1HomfGtxmPYBcV4vMnxd'",
    'mslugx.zip':   "rom: MEDIA + 'AjD6bftusoDknaxUqBzcw0jqn9c'",
    'mslug3.zip':   "rom: MEDIA + 'Mo2xbtV7PoU6AkxSGRZczjVvnEb'",
    'dino.zip':     "rom: MEDIA + 'DuG8b8Xdwopjo6xj92zciQA1nEc'",
    'punisher.zip': "rom: MEDIA + 'NnpVbsW5kotyeZx32tecAUxHnob'",
    'wofsjs.zip':   "rom:'https://aka.doubaocdn.com/s/UO7HPz6K6y'",
    'captcomm.zip': "rom:'https://aka.doubaocdn.com/s/B6h77JFG1u'",
    'doubledr.zip': "rom:'https://aka.doubaocdn.com/s/52JnwNa9yj'",
    'sf2.zip':      "rom:'https://aka.doubaocdn.com/s/aVzQjUQywZ'",
    'sfa.zip':      "rom:'https://aka.doubaocdn.com/s/MMuc2IlVFa'",
    'pfghtj.zip':   "rom:'https://aka.doubaocdn.com/s/F8xHdN5duM'",
    'varth.zip':    "rom:'https://aka.doubaocdn.com/s/1WbZm7iyP9'",
}
for name, old in ROM_OLD.items():
    assert old in s, old
    if name in BIG:
        parts = ', '.join("'assets/roms/%s.part%d'" % (name, i) for i in range(1, BIG[name] + 1))
        new = 'rom: [%s]' % parts
    else:
        new = "rom: 'assets/roms/%s'" % name
    s = s.replace(old, new)

# 5b) 源里直接写本地路径、但单包超过 CF 25MiB 上限的 ROM：生成时替换成分片数组
LOCAL_SPLIT = {
    'lastblad.zip': 2,   # 26,513,398 字节，拆 2 片（20MiB + 余量）
}
for name, nparts in LOCAL_SPLIT.items():
    old = "rom: 'assets/roms/%s'" % name
    assert old in s, old
    parts = ', '.join("'assets/roms/%s.part%d'" % (name, i) for i in range(1, nparts + 1))
    s = s.replace(old, 'rom: [%s]' % parts)

# 6) 提示文案
s = s.replace("$('ldErr').textContent = '无法访问 cdn.emulatorjs.org，请检查网络后重试。';",
              "$('ldErr').textContent = '内核加载失败（assets/ejs/loader.js 没取到），请刷新重试。';")
s = s.replace("'首次运行需从 CDN 下载几 MB 内核，请稍候…'", "'正在加载本地内核（约 8 MB），请稍候…'")

# 7) fetchAsFile 支持分片数组：顺序拉取、拼接后返回同一个 File，进度按总字节累加
old_fetch = """  function fetchAsFile(url, name, onProgress){
    return fetch(url).then(function(res){
      if (!res.ok) throw new Error('HTTP ' + res.status);
      var total = parseInt(res.headers.get('content-length') || '0', 10) || 0;
      if (!res.body || !res.body.getReader){
        return res.blob().then(function(b){
          if (onProgress) onProgress(b.size, b.size || total);
          return new File([b], name, { type:'application/zip' });
        });
      }
      var reader = res.body.getReader(), chunks = [], got = 0, last = 0;
      function pump(){
        return reader.read().then(function(r){
          if (r.done){
            if (onProgress) onProgress(got, total || got);
            return new File([new Blob(chunks, { type:'application/zip' })], name, { type:'application/zip' });
          }
          chunks.push(r.value);
          got += r.value.byteLength || 0;
          var now = Date.now();
          if (onProgress && now - last > 120){ last = now; onProgress(got, total || got); }
          return pump();
        });
      }
      return pump();
    });
  }"""
new_fetch = """  // url 可以是单个地址，也可以是「分片数组」（>25MiB 的 ROM 在 CF Pages 上要拆片，见 assets/roms/*.partN）
  function fetchAsFile(url, name, onProgress){
    var urls = Array.isArray(url) ? url.slice() : [url];
    var chunks = [], got = 0, total = 0, last = 0;
    function finish(){
      if (onProgress) onProgress(got, total || got);
      return new File([new Blob(chunks, { type:'application/zip' })], name, { type:'application/zip' });
    }
    function next(){
      if (!urls.length) return Promise.resolve(finish());
      var u = urls.shift();
      return fetch(u).then(function(res){
        if (!res.ok) throw new Error('HTTP ' + res.status);
        total += parseInt(res.headers.get('content-length') || '0', 10) || 0;
        if (!res.body || !res.body.getReader){
          return res.blob().then(function(b){
            chunks.push(b); got += b.size || 0;
            if (onProgress) onProgress(got, total || got);
            return next();
          });
        }
        var reader = res.body.getReader();
        function pump(){
          return reader.read().then(function(r){
            if (r.done){
              if (onProgress) onProgress(got, total || got);
              return next();
            }
            chunks.push(r.value);
            got += r.value.byteLength || 0;
            var now = Date.now();
            if (onProgress && now - last > 120){ last = now; onProgress(got, total || got); }
            return pump();
          });
        }
        return pump();
      });
    }
    return next();
  }"""
assert old_fetch in s
s = s.replace(old_fetch, new_fetch)

# 文件末尾加一行注释说明来源
s = s.replace('</html>', '<!-- 狂嗨游戏厅 · 本地素材版：所有海报/背景/ROM/BIOS/内核均在 assets/ 下，离线/自托管可直接跑 -->\n</html>')

assert 'media.doubao.com' not in s, 'still has media.doubao.com'
assert 'aka.doubaocdn.com' not in s, 'still has aka.doubaocdn.com'
assert 'cdn.emulatorjs.org' not in s.split('var DATA')[1], 'still references emulator cdn'

open(DST, 'w', encoding='utf-8').write(s)
print('written', DST, len(s), 'bytes (src', orig_len, ')')