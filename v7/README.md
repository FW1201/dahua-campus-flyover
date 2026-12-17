# 大華中學校園巡禮 · v7

[4K 校歌字幕版](https://github.com/FW1201/dahua-campus-flyover/releases/download/v7.0.0/dahua-v7-4K-school-song.mp4)　·　[無字無聲版](https://github.com/FW1201/dahua-campus-flyover/releases/download/v7.0.0/dahua-v7-4K-clean.mp4)　·　[Blender 場景](dahua-campus-v7.blend)　·　[繁體字幕](lyrics.srt)

[24 秒動態對照](dahua-v6-v7-motion.mp4)　·　[實景、v6、v7 九組對照](comparison.jpg)　·　[全片分鏡](shots.jpg)　·　[歌詞截圖](lyrics-check.jpg)

兩版皆為原生 3840 × 2160、24 fps、94 秒，共 2,256 格。使用 H.264、Rec.709，字幕版保留原速校歌和 18 句燒錄歌詞。無字無聲版保留校門校名和立體招牌，適合後續剪輯。動態對照取自 v6、v7 無字版的六個相同時間區段，每段四秒，部分鏡頭的高度與取景已更新。

## 取得影片

4K 影片放在 [GitHub Releases](https://github.com/FW1201/dahua-campus-flyover/releases/tag/v7.0.0)。若要在新下載的專案內使用驗證或比較程式，從專案根目錄執行以下指令。已經有影片時可略過下載。

```sh
gh release download v7.0.0 -R FW1201/dahua-campus-flyover -p 'dahua-v7-4K-*.mp4' -D v7 --skip-existing
gh release download v7.0.0 -R FW1201/dahua-campus-flyover -p 'dahua-v6-4K-*.mp4' -D v6 --skip-existing
shasum -a 256 -c SHA256SUMS.txt
```

## 建議觀看位置

| 片段 | 可對照的變化 |
| --- | --- |
| 00:00–00:10　三民路上空 | 樹林的枝葉輪廓與高度變化、校外街區、屋頂板縫、光電板的天空反光與遠景霧氣 |
| 00:16–00:28　前庭、德賢樓 | 修剪綠籬、碎葉投影、磁磚及雨漬、氣窗與窗簾、空調外機、學生的髮型與步態 |
| 00:28–00:39　凱旋樓與拱廊 | 雨水管、通風百葉、門框、弧頂和陰影下的反射光 |
| 00:39–00:46　教學區水池 | 池邊草葉與石材、樹皮、枝條透光、噴水落點與水面反射 |
| 00:53–00:58　學海一樓 | 室內散射光、磁磚與窗外亮度差 |
| 01:04–01:10　小學部 | 弧形立面以不同角度反射雲層和校舍，入口行人隨鏡頭形成視差 |
| 01:10–01:34　運動場與回望 | 跑道顆粒、草皮磨耗、周圍林帶和不同距離的能見度 |

## 實景依據與推估範圍

校舍輪廓與配置延續[前版空拍與相片比對](../v6/README.md)和[校地參考資料](../v5/SOURCES.md)。[使用者提供的空拍連結](https://www.youtube.com/watch?v=58FXb8irbyg)、[本機空拍](../assets/reference-drone.mp4)、照片及比對方式詳見[來源紀錄](../v6/sources.json)。本片為全 3D 動畫。校舍各時期的照片有差異，未拍到的立面、植栽位置、遠山、校外住宅及車輛為視覺推估，不能用於測量或判斷某日校況。

新增表面和天空素材取自 [Poly Haven](https://polyhaven.com/license)，採 CC0 授權。[素材清單](materials/index.json)保存來源網址、檔名和 MD5。包含兩種草地、兩種柏油、白灰泥、混凝土、樟樹皮、三種樹木的葉片圖和 Kloofendal 局部多雲 HDR 全景。天空用於模擬日間天空與倒影，並非當天楊梅實拍。[材質準備程式](textures.py)將葉片組成枝簇，搭配[有分枝的樹木網格、草葉和綠籬](natural.py)使用。樹冠採交錯枝葉面片，近看仍可能辨認其結構。

[人物](walking_students.py)有 47 組匿名骨架，髮型、五官、書包肩帶及校服細節為手工造型。雙腿以反向運動學控制落腳，肩膀、脊椎與骨盆交替轉動。未使用真實學生臉部照片。近景人物的關節、五官、衣料動態和遠處重複的建築仍有模型感。

## 成片渲染和驗證

- [場景](model.json)含 5,492 個物件、611 根人物骨骼，展開實例約 781 萬個三角形。[模型回讀檢查](model-check.json)確認 21 張材質圖已內嵌，另核對 28 個原始素材檔。
- [渲染程式](renderer.mm)與[著色器](campus.metal)從 24 個方向估算天空光遮蔽，在 8 個位置擷取六面環境倒影。使用 4× MSAA、太陽柔影、人物動態投影、接觸陰影、隨距離增加的霧氣與依攝影機位移估算的約 137 度快門動態模糊。間接光和反射為近似計算，倒影未逐格更新人物和枝葉。
- [攝影機路線](camera.py)已[檢查主要建物範圍](camera-audit.json)，走廊段為刻意入內。[骨架檢查](animation-check.json)取樣左右腳各 106,032 次，檢查膝蓋與腳踝位置。未逐格檢查所有衣物與物體碰撞。
- [媒體檢查](verification.json)涵蓋全長解碼、格式、亮度及三段原曲互相關。[轉場檢查](continuity.json)比對逐格亮度差與分鏡表。逐格比對 18 句燒錄字幕，起訖格均符合時間表。歌詞沿用[原時間表](../v5/music/lyrics-timing.json)，未重新逐字聽審。

## 在 Apple Silicon 重製

可用 Blender 開啟 .blend 調整幾何、鏡頭和骨架。Blender 預覽與成片使用的 Metal 著色器不同，預覽的材質和光照會有差異。重製需保留 v5 的字型與音樂、v7 的 materials，製作對照另需 v6 無字版和原始相片。使用 macOS、Xcode Command Line Tools、FFmpeg、FFprobe 與 Python 3.13。

以下指令會重新產生同名檔案。若已手動編修場景，請略過 build.py，保留 textures.py 以建立渲染用材質。匯出程式適用於目前的固定拓撲和 24 fps 骨架。更動片長、材質命名或骨架時須同步修改匯出與檢查程式。

```sh
cd v7
uv venv --python 3.13 work/env
uv pip install --python work/env/bin/python bpy==5.1.2 numpy==2.5.5 pillow==13.0.0
source work/env/bin/activate
python textures.py
python build.py
python audit_model.py
python export.py
python validate_motion.py
sh compile.sh
python review.py all
bash render.sh
bash finish.sh
python verify.py
python continuity.py
python compare.py
python compare_motion.py
```

校歌與分句來源見 [v5](../v5/README.md)，字型授權見 [Noto Sans CJK](../v5/fonts/LICENSE.txt)。
