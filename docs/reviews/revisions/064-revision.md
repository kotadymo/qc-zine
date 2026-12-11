# 第064話 Phase 2 修正記録

- 対象: `blog/posts/064-qc-qc-story-case.html`
- 元の指摘: QC-064-001（練習問題の回答動作を明記）

## 修正内容

- 問1に適切な判断、問2に仮説の検証方法、問3に効果確認での次の対応を尋ねる文を追加。
- 正答キー1、2、3と選択肢・解説は維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

## 元データの独立再集計

`data/items.csv`をcsv.DictReaderで読み、Phase1検証記録とは別に再集計。baselineは600個、nonconforming132、defect_count151、crack67/packaging38/deformation21/underweight16/overweight9。finalは600個、nonconforming40、defect_count40、crack13/packaging9/deformation18/underweight0/overweight0。baseline line別はA(200,30不適合品,10割れ)、B(200,65,44)、C(200,37,13)。finalはA(200,11,3)、B(200,12,6)、C(200,17,4)。本文の値と一致。改善後の因果を断定しない記述も妥当。

M020/M050の公式範囲対応は検証記録・対応表の主題（QCストーリーの手順、小集団活動の考え方）に沿う。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 64` の結果: Articles 1、Questions 3、Characters 3940、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
