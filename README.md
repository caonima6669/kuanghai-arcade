# 狂嗨游戏厅（本地素材版）

单页 HTML 街机游戏厅：EmulatorJS + FBNeo 内核，36 款街机游戏，所有素材（海报、背景、ROM、BIOS、模拟器内核）都在本仓库 `assets/` 里，可离线/自托管运行。

- 线上（Cloudflare Pages）：https://kuanghai-arcade.pages.dev
- 修改备忘（结构、按键、金手指、已做魔改、大厅基础布局）：见 `游戏厅.md`
- 大厅内置两款可切换皮肤：3 号「白瓷指挥台」、4 号「酒红绒幕剧院」；换肤按钮在导航内，选择仅本地记忆，不改动游戏与模拟器逻辑。

## 目录结构

```
index.html            入口页面（单文件，游戏清单/按键/金手指都在里面的 GAMES 和 MSLUG_CHEAT_INI）
assets/
  bg.jpg              大厅背景
  posters/<id>.jpg    36 张游戏海报
  roms/               32 个 ROM；超过 25MiB 的 4 个拆成了 .partN 分片（CF Pages 单文件上限 25MiB）
  bios/               neogeo.zip（NEO GEO BIOS）、pgm.zip（PGM BIOS）
  ejs/                EmulatorJS 内核（fbneo 核心、语言、解压脚本）
  kofwing/            拳皇 WING 1.91（Flash）：Ruffle 模拟器 + SWF 分片（20MiB + 余量）
  mech/               大厅基础素材、两款皮肤 CSS、透明标题 PNG 与抽屉缩略图
make_index.py         从 page_oro2_src.html（外链素材版主源）生成本地化 index.html 的脚本
test_local.py         本地冒烟测试（Playwright：海报加载 + 四款游戏能启动）
游戏厅.md             修改备忘
```

## 怎么改

1. 改 `index.html`（或改豆包主源 `page_oro2_src.html` 后运行 `python3 make_index.py` 重新生成）。
2. 本地验证：`python3 test_local.py`（会在 8137 端口起 `http.server`，自动点开 kof97 / kov / mslug3 / punisher 截图）。
3. 推送：`git add -A && git commit -m "…" && git push`
4. 部署 Cloudflare Pages：
   ```bash
   cd ~/kuanghai-arcade
   CLOUDFLARE_API_TOKEN=$(cat ~/.cf_token) CLOUDFLARE_ACCOUNT_ID=304744fef9600141d59ce00f5a5e0a95 \
     npx wrangler pages deploy . --project-name kuanghai-arcade --branch main --commit-dirty=true
   ```

## 大文件分片说明

Cloudflare Pages 单文件上限 25 MiB，所以这 4 个 ROM 拆片存放，页面的 `fetchAsFile()` 支持「分片数组」，按顺序拉取后拼回一个 `File` 交给内核：

| ROM | 原大小 | 分片 |
| --- | --- | --- |
| kof97pls.zip | 28,977,362 | `.part1` `.part2`（20 MiB/片） |
| mslugx.zip | 28,493,636 | `.part1` `.part2` |
| mslug3.zip | 80,456,826 | `.part1`–`.part4` |
| lastblad.zip | 26,513,398 | `.part1` `.part2` |

重新拼回整包：`cat kof97pls.zip.part* > kof97pls.zip`。整包备份在 `~/roms_full_backup/`。
以后新加 >25MiB 的 ROM，也要先按 20 MiB 拆片，并在 `GAMES` 里把 `rom` 写成数组，例如：

```js
rom: ['assets/roms/xxx.zip.part1', 'assets/roms/xxx.zip.part2']
```