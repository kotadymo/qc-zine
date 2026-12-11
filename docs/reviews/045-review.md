# 第045話 Phase 3 独立レビュー

- 対象：`blog/posts/045-qc-variable-sampling.html`
- 基準：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Phase 1：`docs/reviews/verification/045-verification.md`
- Phase 2：`docs/reviews/revisions/045-revision.md`
- 判定：**PASS**
- レビュー日：2026-12-11

## 確認結果

- 各練習問題に選択対象を明示する文が加わり、正答キー1、2、3と解説は正しい。
- 独立に再計算した既知σ設計では、良品水準p=.01、悪品水準p=.10、α=.05、β=.10からn≥7.84523、すなわちn=8。許容k範囲は[1.73464847,1.74480430]でk=1.74を含む。受入確率は良品水準0.95138588、悪品水準0.09736928で、両リスク条件を満たす。
- `data/inspection.csv`の50個は合計5000.19g、平均100.0038g、標本標準偏差0.80574947g、最小98.55g、最大102.06g。未知σ例のx̄−2s=98.39230107g、x̄+2s=101.61529893gも記事と一致。
- 計量規準型抜取検査の母集団品質仮定とロット判定を個品全数保証と区別。未知σの教材例や抜取枠の制約も明示している。
- JSAの2級「計量規準型抜取検査」および手法編マトリックスの要求に沿う。

## 検証

`python3 scripts/validate_articles.py --episode 45`：Articles 1、Questions 3、Characters 4042、Errors 0、Warnings 0。

Blogger上のMathJax/SVG表示、外部アイコン配信、データの無作為抽出性と工程正規性は未確認。記事は教材設計と実データの制約を区別している。
