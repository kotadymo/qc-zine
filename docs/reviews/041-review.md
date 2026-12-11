# 第041話 Phase 3 独立レビュー

- 対象：`blog/posts/041-qc-process-capability.html`
- 基準：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Phase 1：`docs/reviews/verification/041-verification.md`
- Phase 2：`docs/reviews/revisions/041-revision.md`
- 判定：**PASS**
- レビュー日：2026-12-11

## 確認結果

- `Cpu`の表示は1.02329に訂正されており、指定値からの計算結果1.02329407を小数第5位に丸めた値と一致。練習問題1〜3にも明示的な問いが加わり、キー1、2、3と選択肢・解説は正確。
- `data/spc_weights.csv` reference群を独立再計算。125個、平均99.86824g、平均範囲1.6152g、最小98.24g、最大101.36g、規格外0個。d2=2.326からσwithin=0.69441101、Cp=0.96004623、Cpu=1.02329407、Cpl=0.89679838、Cpk=0.89679838。記事値と一致。
- 理論例のCp/Cpk計算も正確。安定性・分布・測定適格性の前提と、指数のみで出荷可否や全品適合を保証しない説明を確認。
- JSAの工程能力指数計算・評価項目（3級を含む各級◎）と照合し、本文は要求範囲に沿う。

## 検証

`python3 scripts/validate_articles.py --episode 41`：Articles 1、Questions 3、Characters 3862、Errors 0、Warnings 0。

BloggerでのSVG/数式描画、外部アイコン配信、reference工程の仮定が実データで成立するかは未確認。記事内で評価条件として明示されている。
