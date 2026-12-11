# 第058話 Phase 2 修正記録

- 対象: `blog/posts/058-qc-reliability-system.html`
- 元の指摘: QC-058-001（全3問の問いかけ不足）

## 修正内容

- 問1・2にシステム信頼度、問3に摩耗故障期の特徴を尋ねる文を追加。
- キー1、2、3と選択肢・解説を維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/reliability.csv` baselineを再集計: 各8故障。総稼働時間はmixer674.65h、molder643.91h、cooler635.91h、wrapper764.49h。指数モデルで24時間信頼度は.752321、.742169、.739390、.777907。直列全体は.321150、wrapperを独立同等の並列二台にすると.392475。Phase 1値と一致。教材演習は直列.8×.9=.72、並列1−(.2×.1)=.98。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 58` の結果: Articles 1、Questions 3、Characters 4015、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
