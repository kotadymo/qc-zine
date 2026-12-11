# 第064話 Phase 1 検証記録

- 記事番号：064
- 記事タイトル：【QC検定】QCストーリーで改善活動をまとめる｜事実・仮説・効果をつなぐ【064】
- 検証対象コミット：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 検証日：2026-12-11
- Phase 1（読み取りと記録のみ。記事は変更していない）

## 参照資料

- 日本規格協会「QC検定 各級のレベルと内容」および公式掲載の実践編マトリックス Ver.20150130.2（出典・版は `docs/reviews/sources.md`）。
- 実践編マトリックス pp.1–2、「問題解決型QCストーリー」「小集団改善活動（QCサークル活動など）とその進め方」。級別要求水準は4級手引き Ver.3.2 と4級・3級・2級レベル表を併せて確認。
- `docs/syllabus-mapping.md` M020、M050、および `docs/reviews/syllabus-coverage.csv`。
- `data/README.md`、`data/items.csv`。

## 学習範囲との照合

| 学習単位・公式項目 | 級／要求水準 | 本文の証拠・充足度 |
|---|---|---|
| M020／問題解決型QCストーリー（実践編マトリックス p.1） | 4・3・2級 ◎（実務運用水準） | 現状把握、活動計画、要因解析、対策、効果確認、標準化、反省の流れを段階別成果物とともに記載。問題解決型と課題達成型を区別し、事実・仮説・検証をつなぐ説明がある。解説として充足。記事読了だけで実務能力が得られるとの主張はない。 |
| M050／小集団改善活動（QCサークル活動など）とその進め方（実践編マトリックス p.2） | 4・3級 ◎、2級 ○ | 現場メンバーの自主的活動、関係部署との協力、権限者への申請と活動計画を説明。基本的考え方を扱い充足。ただしサークル運営の詳細手順やメンバー育成は本稿の主題外。 |

## 独立検算

独立検算コード（記事生成スクリプトを使用せず `csv.DictReader` で正本を読込）：

```python
import csv
from collections import Counter, defaultdict

rows = list(csv.DictReader(open("data/items.csv", newline="", encoding="utf-8")))
for phase in ("baseline", "final"):
    part = [r for r in rows if r["phase"] == phase]
    defects = Counter()
    lines = defaultdict(lambda: [0, 0, 0])  # n, nonconforming, cracked
    for r in part:
        for flag in ("crack", "packaging", "deformation", "underweight", "overweight"):
            defects[flag] += int(r[flag])
        a = lines[r["line"]]
        a[0] += 1
        a[1] += int(r["nonconforming"])
        a[2] += int(r["crack"])
    print(phase, len(part), sum(int(r["nonconforming"]) for r in part),
          sum(int(r["defect_count"]) for r in part), dict(defects), dict(lines))
```

実行結果（分類は記事順に並べ替えて表示）：

```text
baseline 600, nonconforming 132, defect_count 151
crack 67, packaging 38, deformation 21, underweight 16, overweight 9
A (200,30,10), B (200,65,44), C (200,37,13)
final 600, nonconforming 40, defect_count 40
crack 13, packaging 9, deformation 18, underweight 0, overweight 0
A (200,11,3), B (200,12,6), C (200,17,4)
```

記事内のbaselineパレート値、累積比率（67/151=44.37%、105/151=69.54%、126/151=83.44%、142/151=94.04%）、ライン別値と率、baseline→final集計はいずれも一致。Bラインの割れ率は44/200=22%、6/200=3%で差19パーセントポイント、baseline割れ67件中Bは44/67=65.67%。記事はfinalを特定施策の因果効果ではなく合成データの記述比較と明記している。

## 練習問題

3問を確認。問題1はパレート図を重点選定と原因確定から区別し正答1。問題2は同一個品の工程前後確認を選び正答2。問題3は前後比較だけで因果・定着を断定せず確認項目を選び正答3。選択肢と解説に誤りはなく、本文の内容で解答できる。いずれも見出しと選択肢から意図は推測できるが、設問として選択を求める疑問文・指示文がない。

## 発見した問題

### QC-064-001（Suggestion）：練習問題に回答指示を明記

- 箇所：「練習問題（オリジナル）」問題1〜3
- 根拠：各問題は状況説明の見出しに選択肢が続き、「どれを選ぶか」を問う本文の指示がない。正解は一意であるため採点上の誤りではないが、回答動作を明記すると形式が明瞭になる。
- 修正案：各問に「適切な判断はどれですか」など短い問いを加える。

## 文章・範囲・HTML所見

- パレートで重点を選ぶことと、因果・真因を証明することを区別。原因候補を検証可能な仮説と追加記録に結び付けている。
- 共通CSVにない材料ロット・搬送条件・工程前後対応情報が欠けることを明記し、原因や改善成果を創作事実として扱っていない。
- 不適合品数（個品フラグ）と不適合件数（分類フラグ合計）、分母、改善前後期間を正しく区別。仮目標10%も教材上の例と明記。
- QCサークル活動は本文中で主体、協力、権限を説明している。映画世界観は非公式教材・創作と明示。
- `python3 scripts/validate_articles.py --episode 64`：Articles 1、Questions 3、Characters 3880、Errors 0、Warnings 0。

## 未確認事項

- ブラウザー上のSVG描画、外部アイコン疎通は未確認。
- 教材の改善後期間は特定対策の記録ではないため、対策の有効性・因果は評価できない。記事にもその制約が明記されている。
