# 第048話 Phase 2 修正記録

- 対象: `blog/posts/048-qc-change-control.html`
- 元の指摘: QC-048-001（全問に明示的な問いがない）

## 修正内容

- 問1に適切な変更管理、問2に初期流動解除の判断、問3に異常時の初動を尋ねる文を追加。
- 正答キー2、1、3および選択肢・解説を維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/spc_weights.csv`を再集計: referenceは125点、平均99.86824g、R̄=1.6152g、規格外0。post_trialは125点、平均100.00992g、R̄=1.0036g、規格外0。記載値に一致。試行データが材料ロットなどの識別情報を欠き、原因・因果や変更承認を証明しないとの記事の留保は妥当。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 48` の結果: Articles 1、Questions 3、Characters 3961、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
