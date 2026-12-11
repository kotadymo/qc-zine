# 第026話 Phase 2 修正記録

- 対象: `blog/posts/026-qc-expectation-clt.html`
- 元の指摘: QC-026-001（全3問に明示的な設問文がない）

## 修正内容

- 問1に期待値を尋ねる文、問2に標本平均の標準偏差を尋ねる文、問3に二法則の説明を選ぶ文を追加。
- 正答キーは1、2、3のまま。選択肢・解説、本文、式、図、データは変更なし。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

Phase 1の数値を独立に再確認: 問1は0×0.25+2×0.75=1.5、問2は2/√25=0.4g。共通データBラインの200件は平均99.47165g、標本SD1.0226347gで、約1.023gの記載に一致。大数の法則と中心極限定理の区別も適切。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 26` の結果: Articles 1、Questions 3、Characters 3941、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
