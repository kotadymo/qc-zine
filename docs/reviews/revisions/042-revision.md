# 第042話 Phase 2 修正記録

- 対象: `blog/posts/042-qc-process-analysis.html`
- 指摘: QC-042-001（問いかけ不足）、QC-042-002（Cp/Cpkの条件を明示）

## 修正内容

- 問1に対応、問2に限界見直し条件、問3に改善判断前の対応を尋ねる文を追加。
- Cp/Cpkの計算前に、安定工程・妥当な分布前提の下で解釈する指数であること、今回の試行期間は条件を確立したものではないため条件付き参考計算に限ることを明記。
- キー2、3、1、表中の指数値・元データは変更なし。ステータスを第2稿／再レビュー待ちに更新。

`data/spc_weights.csv`から独立再集計: 各期間125点。reference mean=99.86824、R̄=1.61520、規格外0。monitor mean=100.13984、R̄=2.07960、規格外3。post_trial mean=100.00992、R̄=1.00360、規格外0。R̄減少は37.87%。値は本文と一致。指数条件については今回の追加により、管理限界非超過だけで安定性・分布妥当性が確定したかのような読みを避けた。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 42` の結果: Articles 1、Questions 3、Characters 4224、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
