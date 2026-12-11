# 第052話 Phase 2 修正記録

- 対象: `blog/posts/052-qc-regression-anova.html`
- 元の指摘: QC-052-001（全3問に直接的な問いがない）

## 修正内容

- 問1に決定係数、問2にF比、問3に扇形残差図の解釈を尋ねる文を追加。
- キー2、1、3および選択肢・解説を維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/regression.csv`全30点からOLSを独立再計算: 切片106.2263144、傾き−1.2035369、SSR62.6265249、SSE34.2615418、F(1,28)=51.18108、R²=.6463802。ANOVA数値は検証記録と一致。演習値はR²=1−25/100=.75、F=40/(20/10)=20。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 52` の結果: Articles 1、Questions 3、Characters 4123、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
