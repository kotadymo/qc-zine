# 第032話 Phase 2 修正記録

- 対象: `blog/posts/032-qc-two-means.html`
- 元の指摘: QC-032-001（全3問で明示的な問いがない）

## 修正内容

- 問1に適切な検定方法、問2にプールした2標本t検定の自由度、問3に対応t統計量を尋ねる文を追加。
- キー1、2、3と選択肢・解説は維持。ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

Phase 1の独立計算結果を確認し、教材の正答を再計算: 各12件の等分散独立群はdf=22。平均差0.4、差SD0.5、n=25の対応tはSE=0.1、t=4。CSV集計の pooled / Welch / paired の平均差、SE、自由度、区間も検証記録にある数値と整合。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 32` の結果: Articles 1、Questions 3、Characters 4276、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
