# 第066話 Phase 2 修正記録

- 対象: `blog/posts/066-qc-spc-case.html`
- 元の指摘: QC-066-001（各練習問題に回答指示を追加）

## 修正内容

- 問1に適切な対応、問2にCp/Cpkの組合せ、問3にロット判定と既知不適合品の処置を尋ねる文を追加。
- 正答キー2、1、3と選択肢・解説を維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

## 数値の再確認

`data/spc_weights.csv`から群平均・範囲を再集計。referenceは25群、平均99.86824g、R̄=1.6152g、σ推定=.694411、Cp=.96005、Cpk=.89680。monitorは平均100.13984g、R̄=2.0796g、σ推定=.894067、Cp=.74566、Cpk=.69352。post_trialは平均100.00992g、R̄=1.0036g、Cp=1.54510、Cpk=1.53744。記事と検証記録の数値に整合。練習問題2もCp=4/(6×.5)=1.333、Cpk=1.5/(3×.5)=1。n=50,c=2で不適合品1個は方式上の合格判定だが、既知不適合品の所定処置は別という説明も正確。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 66` の結果: Articles 1、Questions 3、Characters 4739、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
