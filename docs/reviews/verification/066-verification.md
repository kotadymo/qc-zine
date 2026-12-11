# 第066話 Phase 1 検証記録

- 記事番号：066
- 記事タイトル：【QC検定】管理図・工程能力・検査の総合演習｜管理図が示す異常を追え！【066】
- 検証対象コミット：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 検証日：2026-12-11
- Phase 1（読み取りと記録のみ。記事は変更していない）

## 参照資料

- 日本規格協会「QC検定 各級のレベルと内容」、手法編・実践編マトリックス Ver.20150130.2。取得版・URL・SHA-256は `docs/reviews/sources.md`。
- 手法編マトリックス pp.1–2：「管理図の考え方，使い方」「Xbar-R管理図」「工程能力指数の計算と評価方法」「抜取検査の考え方」「計数規準型抜取検査」。級別要求水準は同資料の凡例に従い確認。
- `data/README.md`、`data/spc_weights.csv`、`data/inspection.csv`、`data/final_summary.csv`。
- 関連する学習単位は既出の管理図・工程能力・抜取検査（本文では第037・042〜045話を参照）。本話は総合演習で、新しい単独単位は追加していない。

## 学習範囲との照合

| 公式項目 | 級／要求水準 | 本文の証拠・充足度 |
|---|---|---|
| Xbar-R管理図 | 4・3・2級 ◎ | 基準期間で限界を計算し、固定限界で監視・改善試行後を確認。群平均と群範囲、管理限界と規格限界を区別し、異常の調査を説明。総合復習として充足。 |
| 工程能力指数の計算と評価方法 | 4・3・2級 ◎ | 群内標準偏差推定、Cp・Cpk式と期間別評価、安定性条件と1.33の非一律性を説明。充足。 |
| 抜取検査・計数規準型抜取検査 | 4・3・2級 ◎ | n=50,c=2の教材例によるロット判定、既知不適合品の処置、OC曲線・リスク、判定後の方式変更禁止を説明。充足。 |

「◎」は実務で運用する要求水準であり、記事の説明範囲を指す。読了だけで実務能力が得られるとの断定はない。正式な出荷判断は権限者・要求・記録の確認が必要と記載。

## 独立検算

元データを `csv.DictReader` で読み、記事の図表生成処理とは独立に群別の平均・範囲と個品検査値を計算した。

```python
import csv, statistics
from collections import defaultdict

groups = defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(open("data/spc_weights.csv", newline="", encoding="utf-8")):
    groups[r["phase"]][r["group"]].append(float(r["weight_g"]))
for phase, g in groups.items():
    means = [statistics.mean(v) for _, v in sorted(g.items(), key=lambda z: int(z[0]))]
    ranges = [max(v)-min(v) for v in g.values()]
    print(phase, len(means), statistics.mean(means), statistics.mean(ranges),
          sum(m > 100.8002104 or m < 98.9362696 for m in means),
          sum(x > 3.4145328 for x in ranges))
    sigma = statistics.mean(ranges)/2.326
    m = statistics.mean(means)
    print("sigma_hat, Cp, Cpk", sigma, 4/(6*sigma), min(102-m,m-98)/(3*sigma))
inspection = list(csv.DictReader(open("data/inspection.csv", newline="", encoding="utf-8")))
print("inspection", len(inspection),
      [(r["sample_order"], r["weight_g"]) for r in inspection if int(r["weight_nonconforming"])])
```

主要出力：reference 25群、x double bar=99.86824g、R bar=1.6152g、Xbar/R限界超過0/0、Cp=0.96005、Cpk=0.89680。monitor 25群、平均100.13984g、R bar=2.0796g、Xbar/R超過1/0、Cp=0.74566、Cpk=0.69352（記事のとおり能力評価保留）。post_trial 25群、平均100.00992g、R bar=1.0036g、超過0/0、Cp=1.54510、Cpk=1.53744。基準管理限界はXbar [98.9362696,100.8002104]g、R上限3.4145328g。候補試行後限界はXbar [99.4308428,100.5889972]g、R上限2.1216104g。

monitor第17群は値102.49, 102.41, 101.36, 104.21, 101.90g、平均102.474g、範囲2.85g、規格外3/5。inspection.csvは50個中sample_order 30の102.06gのみ規格外。final_summary.csv ALL行はbaseline 600個中132不適合、final 600個中40不適合で率22.00%→6.67%。記事の数値は正本と一致。改善試行後の0/125規格外を独立監視済みの証拠や出荷根拠とせず、期間・特性の異なるデータを区別している。

## 練習問題

正答キー2、1、3を確認。問1はXbar異常の調査と個品適合の区別、問2はCp=4/(6×0.5)=1.333…・Cpk=min(1.5,2.5)/(3×0.5)=1、問3はロット判定と全数適合・既知不適合品処置を区別し、いずれも一意で正確。各問題は見出しと選択肢で意図は推測できるが、回答を求める明示的な文がない。

## 発見した問題

### QC-066-001（Suggestion）：練習問題への回答指示を明記

- 箇所：練習問題1〜3
- 根拠：設問見出しに状況は示されるが、何を選ぶかの問いかけがない。正答は一意で採点上の問題はないものの、解答形式を明示すると読み手が迷わない。
- 修正案：問1「適切な対応はどれですか」、問2「CpとCpkの組合せはどれですか」、問3「ロット判定として適切な説明はどれですか」などを追加。

## 文章・図表・データ所見

- 管理限界と製品規格、工程能力とロット判定を分離。基準限界を他期間に適用し、監視期間の異常を調査対象としている。
- `spc_weights.csv`、`inspection.csv`、`final_summary.csv`の対応識別がないことを明記し、別データを結合して出荷判断していない。
- 改善試行後の限界超過なしを安定性の証明とせず、連・傾向・分布・測定などを残課題としている。
- 映画本編と教材創作を区別。
- `python3 scripts/validate_articles.py --episode 66`：Articles 1、Questions 3、Characters 4675、Errors 0、Warnings 0。

## 未確認事項

- ブラウザーでのSVG/MathJax表示と外部アイコン配信。
- 監視・改善試行期間の工程条件や原因、個品記録との実務上の対応関係。CSVには含まれず、記事も断定していない。
