# 第050話 Phase 2 修正記録

- 対象: `blog/posts/050-qc-correlation.html`
- 元の指摘: QC-050-001（全3問に明示的な問いがない）

## 修正内容

- 問1に相関係数、問2に適切な確認・解釈、問3に相関係数の解釈を尋ねる文を追加。
- 正答キー1、2、3と選択肢・解説を維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/regression.csv`全30行を独立再計算: x̄=29.87、ȳ=70.276667、Sxx=43.2354、Syy=96.888067、Sxy=−52.0354、r=−.803978。ライン別rはA=−.947702、B=−.709340、C=−.861845。検証記録と一致。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 50` の結果: Articles 1、Questions 3、Characters 3465、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
