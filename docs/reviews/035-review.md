# 第035話 Phase 3 独立レビュー

- 対象：`blog/posts/035-qc-contingency.html`
- 基準：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Phase 1：`docs/reviews/verification/035-verification.md`
- Phase 2：`docs/reviews/revisions/035-revision.md`
- 判定：**PASS**
- レビュー日：2026-12-11

## 確認結果

- 基準版と現行版を比較し、管理状態と問題1〜3の明示的な問いかけ追加を確認した。設問の選択対象は明確で、正答キー1、2、3と説明が正しい。
- `data/test_contingency.csv` の[[76,14],[34,16]]を独立再計算。周辺度数90/50、110/30、総数140。期待度数[[70.7142857,19.2857143],[39.2857143,10.7142857]]、Pearson χ²=5.16255892、df=1、p=0.02307887、5%臨界値3.84145882。包装不適合率は14/90=15.56%、16/50=32.00%、差16.44パーセントポイント。記事と一致。
- 独立性・期待度数・観測単位の前提、非棄却と独立の証明の違い、関連と因果の区別を確認。期待度数は本文の目安5以上を満たす。
- JSAの2級レベル表および手法編マトリックスにある分割表による検定と照合し、内容は要求範囲に沿う。

## 検証

`python3 scripts/validate_articles.py --episode 35`：Articles 1、Questions 3、Characters 3761、Errors 0、Warnings 0。

Blogger上のMathJax/SVG描画、外部アイコン配信、教材データにおける独立性仮定の現実適合性は未確認。記事は仮定付きの架空教材と明記している。
