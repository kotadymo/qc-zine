# 第044話 Phase 2 修正記録

- 対象: `blog/posts/044-qc-attribute-sampling.html`
- 元の指摘: QC-044-001（問題3の設問指示がない）

## 修正内容

- 問題3に「抜取方式を決める際の適切な進め方はどれでしょうか」を追加。問1・2はすでに明示的な質問なので変更なし。
- 正答キー3と選択肢・解説は維持。ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/inspection.csv`を再確認: n=50で重量規格外はsample_order 30の102.06gのみ。n=50,c=2ならX=1で合格。教材計算の設問1は(.9)^10=.348678、キー2。OC計算は検証記録の二項モデル値に一致。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 44` の結果: Articles 1、Questions 3、Characters 3633、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
