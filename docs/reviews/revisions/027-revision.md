# 第027話 修正記録

- 記事：`blog/posts/027-qc-sampling-distributions.html`
- Phase 1記録：`docs/reviews/verification/027-verification.md`
- 修正日：2026-12-11
- 基準コミット：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 状態：第2稿／再レビュー待ち／Blogger未投稿

## 対応した指摘

### QC-027-001（Suggestion）：各問題に明示的な問いかけを追加

- 問題1：「この条件に適した分布と自由度の組合せはどれですか。」
- 問題2：「カイ二乗統計量はいくつですか。」
- 問題3：「分子側・分母側の順で表したF分布の自由度はどれですか。」

各小問のシナリオに対応する回答対象を明記した。正解キー2、3、1および解説は維持。

## 変更規模と確認

- 練習問題数：3問から3問。
- 数式・数値・表：変更なし。Phase 1で独立検算済みの値を保持。
- `scripts/validate_articles.py --episode 27`：Characters 3,889字から3,956字（+67字）、Questions 3、Errors 0、Warnings 0。
- メタデータを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

## 残された問題・再レビュー事項

- t、χ²、Fの自由度と確率点の表記、分布適用条件を再レビューで確認する。
- Blogger/MathJax表示と外部アイコン配信は未確認。
