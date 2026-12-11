# 第043話 Phase 3 独立レビュー

- 対象：`blog/posts/043-qc-inspection.html`
- 基準：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Phase 1：`docs/reviews/verification/043-verification.md`
- Phase 2：`docs/reviews/revisions/043-revision.md`
- 判定：**PASS**
- レビュー日：2026-12-11

## 確認結果

- 問題1〜3に明確な回答指示が追加され、正答キー2、1、3および選択肢・解説に誤りがない。
- `data/inspection.csv`を再確認。training_lotは50個で、重量規格98〜102gを外れるのはsample_order 30の102.06gだけ（1/50=2%）。仮のn=50,c=2ならロット合格、c=0なら不合格という説明が正しい。
- ロット合格と全個品の適合保証を区別し、既知の不適合品の処置、抽出計画とロット母数が不明な制約、他品質特性の確認を説明している。全数・抜取・無試験の定義も本文と公式範囲に沿う。
- JSAの4級手引き・レベル表、3級・2級レベル表と手法編マトリックスの検査・抜取検査項目を照合した。

## 検証

`python3 scripts/validate_articles.py --episode 43`：Articles 1、Questions 3、Characters 3944、Errors 0、Warnings 0。

BloggerでのSVG描画、外部アイコン配信、training_lotの無作為抽出やロット総数は未確認。記事はこの限界を明記している。
