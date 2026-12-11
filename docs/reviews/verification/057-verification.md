# 第057話 Phase 1 検証記録

- 記事番号：057
- 記事タイトル：【QC検定】故障率・MTBF・MTTR｜包装機はいつ故障する？【057】
- 対象：`blog/posts/057-qc-reliability.html` 全文、reliability.csv全64行、baseline machine summaries, exponential reliability/availability examples, quiz
- 検証対象コミット：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 検証日：2026-12-11
- Phase 1。記事は変更していない。

## 参照資料

- 日本規格協会「QC検定 各級のレベルと内容」、`docs/reviews/sources.md`記載の2026-12-11取得版。
- 2級レベル表 Ver.20150130.2 PDF p.1（耐久性・保全性・設計信頼性、信頼性データのまとめ方と解析）、https://webdesk.jsa.or.jp/pdf/qc/md_4927.pdf
- 手法編マトリックス Ver.20150130.2 PDF p.2（耐久性等：2級○、信頼性データ整理/解析：2級○*）、https://webdesk.jsa.or.jp/pdf/qc/md_4806.pdf
- `docs/syllabus-mapping.md` M117/M120、`data/README.md`、`data/reliability.csv`

## 学習範囲との照合

| 学習単位 | 公式項目・出典 | 級／要求水準 | 本文の証拠・充足度 |
|---|---|---|---|
| M117 | 2級レベル表「耐久性，保全性，設計信頼性【定義と基本的な考え方】」、手法編マトリックスp.2 | 2級○ | 信頼性、耐久性、保全性、アベイラビリティの違いを定義・包装機例で整理。**充足** |
| M120 | 2級レベル表「信頼性データのまとめ方と解析【定義と基本的な考え方】」、手法編マトリックスp.2 | 2級○*（*は追加項目） | 稼働・修復時間の集計、MTBF/MTTR、経験的故障頻度、指数モデル参考計算と制約を説明。**充足** |

## 独立データ検証

`data/reliability.csv`をphase×equipmentで集計。記録は4設備×2期間×8周期=64行、failure列は全行1。

```python
import csv, collections, math
rows=list(csv.DictReader(open('data/reliability.csv')))
D=collections.defaultdict(list)
for r in rows: D[(r['phase'],r['equipment'])].append(r)
for key,rs in sorted(D.items()):
    up=sum(float(r['operating_h']) for r in rs)
    repair=sum(float(r['repair_h']) for r in rs)
    failures=sum(int(r['failure']) for r in rs)
    print(key,len(rs),up,repair,up/failures,repair/failures,failures/up,up/(up+repair))
```

- baseline wrapper: 8 cycles, uptime sum764.49h, repair sum31.30h, 8 failures. MTBF=95.56125h, MTTR=3.9125h, empirical rate=8/764.49=.0104644927 failures/h, cycle uptime fraction=764.49/(764.49+31.30)=.9606680. Article rounding and percentages match.
- wrapper cycles 1–8 are 90.21/2.60, 87.14/2.48, 106.34/5.57, 100.29/5.05, 91.94/4.60, 91.31/3.37, 91.87/5.94, 105.39/1.69 hours; totals match table. Cycle 2 and 3 distinguish observed times on either side of the mean.
- Under explicit constant-rate exponential approximation, R(24)=exp(−.0104644927×24)=.7779074 (77.7907%, about77.8%). The article qualifies the assumption and does not claim it is validated by eight cycles.
- baseline equipment checks (h): mixer uptime674.65/repairs27.93 -> MTBF84.33125, MTTR3.49125, rate.01185800; molder643.91/27.22 ->80.48875,3.4025,.01242410; cooler635.91/26.36 ->79.48875,3.295,.01258040; wrapper matches above. Displayed rounding and ranking are correct.
- Availability formula for the observed uptime/repair-only renewal cycles gives the same uptime ratio. The article distinguishes this restricted ratio from whole-factory operating rate, notes omitted planned/other stops, and conditions long-run MTBF/(MTBF+MTTR) on assumptions.
- Quiz1 480/6=80h. Quiz2 12/4=3h. Quiz3 correctly interprets MTBF as the observed average and not a guarantee/constant hazard proof. Keys1,2,3 accurate.

## 練習問題・問いかけ

All answers and explanations are correct. The headings provide the data/context but do not directly ask what to compute or conclude. A brief question prompt in each would make the response task explicit.

## 発見した問題

### QC-057-001 — Suggestion：練習問題への明示的な問いかけ

- 箇所：練習問題1〜3
- 問題：数値/解釈のテーマ見出しと選択肢だけで、何を答えるか直接尋ねていない。
- 修正案：問1「MTBFはいくつでしょうか」、問2「MTTRはいくつでしょうか」、問3「MTBF=100時間の解釈として適切なのはどれでしょうか」を追加。正答変更不要。

## 文章・図表・HTML所見

- 信頼性機能、修復可能設備のMTBF、MTTF、MTTR定義を区別し、停止時間の含め方を組織で定義する注意あり。
- 経験的故障頻度と瞬間故障率/ハザードを同一視せず、指数分布を参考仮定として限定。平均は次の故障時刻を保証しない。
- CSVの打切りなしという教材仕様、8件/設備の限界、設備を混ぜない分析、アベイラビリティと無故障確率の違いを明記。重大な数値・技術誤りなし。

## 未確認事項

- Blogger/MathJax/SVG表示、外部アイコン疎通。
- 故障時間が指数分布/一定ハザードに従うか、周期が独立か、停止時間定義が実設備に合うか。記事も仮定または定義依存として留保。
