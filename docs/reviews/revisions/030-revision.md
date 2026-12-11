# 第030話 Phase 2 修正記録

- 対象: `blog/posts/030-qc-mean-test.html`
- 元の指摘: QC-030-001（問題2・3に明示的な設問文がない）

## 修正内容

- 問題2に検定判断を尋ねる文、問題3に第一種の誤りの例を選ぶ文を追加。問題1は見出しが直接の問いなので変更なし。
- 正答キー1、3を含め、選択肢・解説は変更なし。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

## 数値の再確認

`data/test_weights.csv`のmean群を独立集計: n=24、平均100.56625g、標本SD0.81478625g、SE0.16631755g、t=3.40463、df=23。Phase 1記録と一致。理論例のz=(100.4−100)/(1/√25)=2、両側p≈0.04550。設問2は0.03≤0.05で棄却、設問3の第一種誤りは真の帰無仮説の棄却で、キーに誤りなし。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 30` の結果: Articles 1、Questions 3、Characters 3757、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
