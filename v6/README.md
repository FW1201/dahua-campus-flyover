# 大華中學校園巡禮 · v6

[4K 校歌字幕版](https://github.com/FW1201/dahua-campus-flyover/releases/download/v7.0.0/dahua-v6-4K-school-song.mp4)　·　[4K 無字無聲版](https://github.com/FW1201/dahua-campus-flyover/releases/download/v7.0.0/dahua-v6-4K-clean.mp4)　·　[Blender 場景](dahua-campus-v6.blend)　·　[分句字幕](lyrics.srt)

[實景與兩版對照](comparison.jpg)　·　[15 段分鏡](shots.jpg)　·　[18 句歌詞抽查](lyrics-check.jpg)　·　[媒體驗證](verification.json)

兩版都是 94 秒、3840 × 2160、24 fps、2,256 格，H.264 / Rec.709。字幕版從專案內的校歌 MP3 重新合成 AAC 立體聲，維持原速與 v5 分句，片頭字卡於 5.75 至 6.5 秒淡出。乾淨版沒有配樂、片頭字卡或歌詞，建築招牌保留在場景內。

## 取得影片

4K 影片放在 [GitHub Releases](https://github.com/FW1201/dahua-campus-flyover/releases/tag/v7.0.0)。若要在新下載的專案內使用驗證或比較程式，從專案根目錄執行以下指令。已經有影片時可略過下載。

```sh
gh release download v7.0.0 -R FW1201/dahua-campus-flyover -p 'dahua-v7-4K-*.mp4' -D v7 --skip-existing
gh release download v7.0.0 -R FW1201/dahua-campus-flyover -p 'dahua-v6-4K-*.mp4' -D v6 --skip-existing
shasum -a 256 -c SHA256SUMS.txt
```

## 影像依據

[素材路徑與 SHA-256 紀錄](sources.json)　·　[鏡頭切換檢查](continuity.json)

使用者指定的 [DFLY7350 桃園楊梅區大華高中](https://www.youtube.com/watch?v=58FXb8irbyg) 片長與[專案空拍檔](../assets/reference-drone.mp4)相符。將公開縮圖去除上下黑邊，與本機影片 3,963 格逐格比對，最接近的是零起算第 1,555 格，約 00:51.89。以 160 × 90 灰階計算，平均絕對差約 4.23 / 255。這次用本機空拍檔做多角度目視對照，沒有把網路影片嵌入成片。

| 依據 | 用於重建的部位 |
| --- | --- |
| 空拍 00:15–00:30、01:35–02:08、[前方空拍照](../assets/reference-aerial.jpeg) | 前庭動線、紅頂校舍的相對位置、道路、林帶與鄰里 |
| 空拍 00:40–01:25、[反向空拍照](../v5/reference/provided/空拍校地.jpg)、[看台照片](../v5/reference/provided/操場圖片.jpg) | 下沉跑道、藍色邊帶、階梯席、斜柱棚、雙球場及防護墊 |
| [校門](../v5/reference/provided/校門圖片細節.jpeg)、[孔子像](../v5/reference/provided/校門口孔子雕像.jpeg)、[行政樓](../v5/reference/provided/前庭行政樓細節.jpeg)、[風雨走廊](../v5/reference/provided/前庭外環風雨走廊.jpg) | 校門尺度與分縫、警衛室、月牙綠籬、雕像衣褶、德賢樓白磚柱列與窄窗、空調及花架 |
| [凱旋樓](../v3/reference/凱旋樓.jpeg)、[前棟](../v3/reference/校舍前棟細節.jpeg)、[水池](../v3/reference/教學區水池.jpg) | 凱旋樓西向入口、弧頂與板架、校旗前拱廊、中庭樹木、植栽及水面 |
| [走廊](../v5/reference/provided/教室內部空間細節.jpeg)、[定得樓](../v3/reference/大華中學_定得樓_-_panoramio.jpg)、[小學部](../v5/reference/provided/小學部_校方網站立面參考.jpg) | 室內窗框、燈具與佈告欄、圓角立面、弧形校舍和招牌 |

不同年代的資料有差異。小學部、光電板及車位沿用 [v5 校園配置與來源](../v5/SOURCES.md)，凱旋樓採空拍中的弧頂造型，保留後期光電板。建物相對位置以 v5 人工描繪的座標為基礎，未重新測量。影片和照片未涵蓋的背面、警衛室側面、鄰屋、植栽、車輛、遠山與高差採視覺推估。住宅使用重複模組，學生為簡化匿名角色，雕像為造型近似。玻璃反射、天空和水面採程序材質。這是建築動畫，精度不適合工程量測。

## 製作與檢查

- [建模主程式](build.py)、[校舍](architecture_details.py)、[景觀與建築增補](landscape.py)、[人物骨架](walking_students.py)、[攝影機](camera.py) 可分別調整。相機運動涵蓋原有全長，將兩段學生特寫的時間分配給拱廊、屋頂和球場。人物仍在場景內行走。
- [場景統計](model.json) 包括 3,699 個 Blender 物件與 611 根人物骨骼。匯出網格按實例展開約 576 萬個三角形。成片由 Metal 離線算圖，使用 4× MSAA、反向深度、靜態和動態陰影、螢幕空間環境遮蔽與程序天空。每格取自新的 3D 鏡頭。
- [相機檢查](camera-audit.json) 逐格檢查主要建物包圍盒，走廊為刻意入內。[人物檢查](animation-check.json) 檢查 47 套骨架的膝踝方向與相機位移。未驗證每一格的衣物、人物彼此與全部植栽碰撞。近景仍可看出簡化的枝葉與五官。
- 15 鏡起、中、尾共 45 張試渲染。成片檢查包含格式、全長解碼、逐格縮圖亮度、音訊三段互相關、15 鏡中點及 18 組歌詞。歌詞採用 [v5 時間表](../v5/music/lyrics-timing.json)，沒有重新逐字聽審。

## 在 Apple Silicon 上重製

可直接開啟 Blender 模型修改場景與動畫。Blender 內建 Eevee 預覽和成片的 Metal 材質、光照及後製會有差異。要重現成片外觀，使用下列流程。建模與匯出測試版本為 Python 3.13、bpy 5.1.2，需 macOS Metal、Xcode Command Line Tools、FFmpeg 與 FFprobe，保留同層 v5 的字型及音樂。重新建模會覆寫 v6 模型，已手動改過模型時請直接從匯出步驟開始。

```sh
cd v6
uv venv --python 3.13 work/env
uv pip install --python work/env/bin/python bpy==5.1.2 numpy==2.5.5 pillow==13.0.0
source work/env/bin/activate
python build.py
python export.py
python validate_motion.py
sh compile.sh
python review.py all
bash render.sh
bash finish.sh
python verify.py
python continuity.py
python compare.py
```

匯出器適用於此版的固定拓撲、24 fps 與剛性分組骨架。改動人物或片長時，也要調整匯出與驗證程式的固定格數及骨骼索引。字幕版由乾淨版再合成，修改歌詞時間請同步維護 v5 的分句 JSON 與 SRT。v5 的 Noto Sans CJK 授權見 [LICENSE](../v5/fonts/LICENSE.txt)。
