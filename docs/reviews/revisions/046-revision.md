# 第046話 Phase 2 修正記録

- 対象: `blog/posts/046-qc-measurement.html`
- 元の指摘: QC-046-001（問題3の設問文がない）

## 修正内容

- 問題3に「官能検査の設計として適切なのはどれでしょうか」を追加。問題1・2は直接の問いがあるので変更なし。
- 正答キー3と選択肢・解説は維持。ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/measurement.csv`を独立集計: 60測定、10参照物、A平均誤差+.008g、参照物内平方和.165933g²、プールSD.091086g。Bは平均誤差+.247667g、平方和.226600g²、SD.106442g。Phase 1値と一致。問題1の平均誤差+.2g、問題2の校正説明も正確。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 46` の結果: Articles 1、Questions 3、Characters 4200、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
