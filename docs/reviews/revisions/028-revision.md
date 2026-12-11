# 第028話 Phase 2 修正記録

- 対象: `blog/posts/028-qc-standard-error.html`
- 元の指摘: QC-028-001（全3問に明示的な問いがない）

## 修正内容

- 問1に標本平均の標準誤差、問2に一標本t統計量の自由度、問3に対応するz値を尋ねる設問文を追加。
- 正答キー1、2、3と選択肢・解説は維持。本文・式・表・図・データに変更なし。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

## 検証

各値を再計算: 2/√64=0.25g、16−1=15、(100.4−100)/(1/√25)=2。共通データのbaseline Bライン平均99.47165g、標本SD1.0226347gから推定標準誤差は1.0226347/√200=0.0723112gで、Phase 1記録と整合。

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 28` の結果: Articles 1、Questions 3、Characters 3892、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
