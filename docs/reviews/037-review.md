# 第037話 Phase 3 独立レビュー

- 対象：`blog/posts/037-qc-xbar-r-s.html`
- 基準：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Phase 1：`docs/reviews/verification/037-verification.md`
- Phase 2：`docs/reviews/revisions/037-revision.md`
- 判定：**PASS**
- レビュー日：2026-12-11

## 確認結果

- Phase 2で問題1〜3に上方Xbar限界、上方R限界、判読手順の明確な問いが追加され、既存のキー1、2、3を変えていないことを確認。
- `data/spc_weights.csv` を独立に群別集約。referenceは25群でx double bar=99.86824g、R bar=1.6152g、s bar=0.67513460g。monitorは100.13984g、2.0796g、0.83376702g。post_trialは100.00992g、1.0036g、0.39049375g。基準管理限界を適用した異常群はmonitor第17群のみ（平均102.474g、R=2.85g、s=1.07104155g）。
- A2=.577、D3=0、D4=2.114、A3=1.427、B3=0、B4=2.089を用いたXbar-R/S限界はPhase 1記録の値と整合する。群平均異常と群内範囲、個品規格の判断が記事で区別されている。練習問題も101.154g、4.228g、群内ばらつきを先に見る順序で正しい。
- JSAの3級Xbar-R、2級Xbar-s管理図の項目・要求水準に沿い、合理的群分け、基準限界を固定する監視、異常の解釈を確認した。

## 検証

`python3 scripts/validate_articles.py --episode 37`：Articles 1、Questions 3、Characters 4254、Errors 0、Warnings 0。

BloggerでのSVG/数式描画、外部アイコン配信、架空工程の正規性・独立性は未確認。記事中では適用条件と限界を説明している。
