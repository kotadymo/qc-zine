# 第038話 Phase 2 修正記録

- 対象: `blog/posts/038-qc-individual-chart.html`
- 元の指摘: QC-038-001（全3問に明示的な設問文がない）

## 修正内容

- 問1に2・3点目の移動範囲、問2に上方管理限界、問3に適切な適用説明を尋ねる文を追加。
- 正答キー2、3、1と解説は維持。本文・表・図・CSV数値は変更なし。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/spc_individual.csv`先頭25点の基準期間集計（平均99.9064g、平均MR.8850g）からX限界は99.9064±2.66×.885=[97.5523,102.2605]g、MR上限は3.267×.885=2.8913g。検証記録と一致。教材問題もMR=1,3g、UCL=102.66gを再確認。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 38` の結果: Articles 1、Questions 3、Characters 3871、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
