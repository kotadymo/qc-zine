# QC検定 全70話の図表一括生成手順（Windows / PowerShell）

## 目的と対象
- 本編全70話のHTMLと共通CSVを走査する。定量図はPythonで再計算、残りの既存SVG概念図はPNG化する。
- 図表が存在しない記事はHTML表・本文のまま。全記事にPNGが必ず1枚以上あるわけではない。図表計画にあるが本文に未作成の概念図・補助図は、必要に応じて校閲時に追加する。
- 画像生成AIは不要。アイキャッチ・HTML表・数式は対象外。
- 既存figureの番号を維持し、追加図は末尾番号。追加図の挿入位置は別途確認する。
- 出力先の既存同名PNGを上書きする。古い余剰PNGは自動削除しない。GitHubへのpushやHTML編集は行わない。
- 原稿の数値と図の照合、概念図の文字・矢印の目視確認、Blogger表示確認は公開前に必要。

## 1. 準備

Python 3.11または3.12、Git、PowerShellを用意する。GitHubの両リポジトリへアクセスできることを確認する。既にclone済みならcloneは不要。

```powershell
cd C:\work
git clone https://github.com/kotadymo/qc-zine.git
git clone https://github.com/kotadymo/blog-img.git
cd qc-zine
git pull --ff-only
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r scripts/requirements-qc.txt
```

Python 3.11を使用する場合は py -3.11 に変更する。仮想環境をactivateしなくても上記のようにpython.exeを直接実行できる。

## 2. データ検証・図表一覧

```powershell
.\.venv\Scripts\python.exe scripts/validate_datasets.py
.\.venv\Scripts\python.exe scripts/generate_all_qc_graphs.py --list
```

CSV17ファイルの検証がPASSすることを確認する。--listは画像を作らず、対象と件数を表示する。

## 3. 試しに数枚生成

```powershell
.\.venv\Scripts\python.exe scripts/generate_all_qc_graphs.py --episode 9 11 37 38 --out build/qc-graphs-test
```

既存の日本語フォント（Noto Sans CJK JP、游ゴシック、メイリオなど）を自動選択する。見つからない場合はインストールするか、ファイルを明示する。

```powershell
.\.venv\Scripts\python.exe scripts/generate_all_qc_graphs.py --episode 9 11 --font "C:\Windows\Fonts\meiryo.ttc" --out build/qc-graphs-test
```

フォントパスは実在するファイルに変更する。文字化け・図の欠け・軸・凡例・管理限界を確認する。

## 4. 全70話を一括処理

```powershell
.\.venv\Scripts\python.exe scripts/generate_all_qc_graphs.py
```

標準の出力先は build/qc-graphs/。PNGの幅は1200px、高さは図ごとに変わる。--width 1600 のように変更できる。

- qc-009-01.png：第009話の図1
- qc-037-01.png ～ qc-037-04.png：第037話の管理図
- figure-manifest.csv：記事・図番号、画像名、生成方法、データ源、元キャプション、予定URL
- episode-coverage.csv：全70話の処理対象・PNG数・HTML表のみの回

Excelで開けるようCSVはUTF-8 BOM付き。エラーが出た場合はpushせず修正して再実行する。既存の出力が混じらないよう、初回は空の出力先を使う。

## 5. blog-imgへコピーしてpush

qc-zineとblog-imgを同じ親フォルダにcloneした場合。

```powershell
cd ..\blog-img
git pull --ff-only
New-Item -ItemType Directory -Force qc\graphs | Out-Null
Copy-Item ..\qc-zine\build\qc-graphs\qc-*.png qc\graphs\
git add -- qc/graphs
git status --short
git diff --cached --stat
git commit -m "Add QC series teaching graphs"
git push origin main
```

既存のqc/iconやqc/images、ITIL・PMBOK画像は変更しない。予定URLの例：
https://raw.githubusercontent.com/kotadymo/blog-img/main/qc/graphs/qc-009-01.png

manifestはqc-zine側で保管し、画像だけをblog-imgへ登録する。画像が実在することを確認した後に記事HTMLを更新する（このスクリプトは未登録URLの挿入を行わない）。

## 6. 注意事項
- 第038話は本文と一致する最初の25点を基準に、24個の移動範囲を使う。
- 第037話の図順はR、X̄(R方式)、s、X̄(s方式)。
- 第012話の層別図はA/B/Cを1枚にまとめる。
- 第065話は異なる単位の区間を別パネルにする。
- 第029話の反復信頼区間は固定seedの独立シミュレーション。実工場のデータではない。
- 元SVGの概念図はラベルを日本語フォントのパスに変換して描画する。図形のレイアウト自体の修正は別工程。
- データの真因・因果効果は証明されていない。単純な確率モデルを使う箇所は教材用。
- 旧 scripts/plot_qc_figures.py は主要図の旧版。公開用一括生成には generate_all_qc_graphs.py を使用する。

- SVGの矢印マーカーを使う図（第016話、第019話）は、矢印が欠落しないよう resvg-py で描画する。依存関係を更新してから再生成する。
