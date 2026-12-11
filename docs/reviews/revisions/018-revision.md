# 第018話 Phase 2 修正記録

- 対象記事: `blog/posts/018-qc-matrix.html`
- 基準コミット: `1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 修正日: 2026-12-11 UTC
- 状態: 第2稿／再レビュー待ち／Blogger未投稿
- Phase 1記録: `docs/reviews/verification/018-verification.md`

## 修正した指摘

### QC-018-MAJ-01（Major）— 3問とも明示的な回答指示がない

- 修正前: 各練習問題の選択肢の前に小見出しだけがあり、何を選ぶかを直接尋ねる設問文がない。
- 修正後: 問1で問題と調査手段の対応に適した方法、問2で関係記号を使う適切な方法、問3で調査手段の選び方をそれぞれ明示的に尋ねる一文を追加。
- 根拠: Phase 1が確認した意図・選択肢・解説に沿う問い文。正解番号1、2、3は変更なし。

## 独立数値確認・変更量

- `data/items.csv`のbaselineで割れ67、包装38、変形21、重量不足16、重量超過9、重量不足＋超過25を確認。L型マトリックスの便宜的尺度（◎3、○2、△1、―0）で列合計は外観確認8、重量測定3、包装確認8、記録様式統一8。重量行を2倍とする例は3×2=6点。計算・表に変更不要。
- 文字数: 修正前3,804字、修正後3,883字（`validate_articles.py`の可視本文・空白除外測定）。
- 練習問題: 3問のまま。数式・表・図は変更なし。
- 他の修正指摘: なし。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 18` の結果: Articles 1、Questions 3、Characters 3883、Errors 0、Warnings 0。
