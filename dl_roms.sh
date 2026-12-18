#!/usr/bin/env bash
# 下载 14 个 ROM + 2 个 BIOS 到 assets/roms、assets/bios（失败自动重试 3 次）
set -u
ROOT="$HOME/kuanghai-arcade/assets"
M="https://media.doubao.com/space/api/box/stream/download/all_by_mount_point"
LIST="$ROOT/../dl_list.txt"
cat > "$LIST" <<EOF
roms kovytzy.zip https://aka.doubaocdn.com/s/trnVtiKONj
roms orlegend.zip https://aka.doubaocdn.com/s/MbhFE45lpI
roms kof97pls.zip https://aka.doubaocdn.com/s/BbWoU7NFs3
roms mslug2.zip ${M}/R1S5b9q1HomfGtxmPYBcV4vMnxd
roms mslugx.zip ${M}/AjD6bftusoDknaxUqBzcw0jqn9c
roms mslug3.zip ${M}/Mo2xbtV7PoU6AkxSGRZczjVvnEb
roms dino.zip ${M}/DuG8b8Xdwopjo6xj92zciQA1nEc
roms punisher.zip ${M}/NnpVbsW5kotyeZx32tecAUxHnob
roms wofsjs.zip https://aka.doubaocdn.com/s/UO7HPz6K6y
roms captcomm.zip https://aka.doubaocdn.com/s/B6h77JFG1u
roms doubledr.zip https://aka.doubaocdn.com/s/52JnwNa9yj
roms sf2.zip https://aka.doubaocdn.com/s/aVzQjUQywZ
roms sfa.zip https://aka.doubaocdn.com/s/MMuc2IlVFa
roms pfghtj.zip https://aka.doubaocdn.com/s/F8xHdN5duM
bios neogeo.zip ${M}/Ufu4biELuoaogwxgR4zcSzuln4c
bios pgm.zip https://aka.doubaocdn.com/s/edGDpsAPbu
EOF
one(){
  local dir="$1" name="$2" url="$3"
  local out="$ROOT/$dir/$name"
  for i in 1 2 3; do
    curl -sSL --retry 2 --retry-delay 2 --max-time 900 -C - -o "$out" "$url" && [ -s "$out" ] && { echo "DONE $name $(stat -c%s "$out")"; return 0; }
    sleep 2
  done
  echo "FAIL $name"
  return 1
}
export -f one
export ROOT
cat "$LIST" | xargs -P 4 -L 1 bash -c 'one "$@"' _
echo ALL_FINISHED
ls -la "$ROOT/roms" "$ROOT/bios"