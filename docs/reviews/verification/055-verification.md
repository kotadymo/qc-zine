# 第055話 Phase 1 検証記録

- 記事番号：055
- 記事タイトル：【QC検定】二元配置実験と交互作用｜材料と温度を同時に比べたい【055】
- 対象：`blog/posts/055-qc-two-way-anova.html` 全文、doe.csv反復あり/なしANOVA、平均図、F確率点、全練習問題3問
- 検証対象コミット：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 検証日：2026-12-11
- Phase 1。記事は変更していない。

## 参照資料

- 日本規格協会「QC検定 各級のレベルと内容」、`docs/reviews/sources.md`記載の2026-12-11取得版。
- 2級レベル表 Ver.20150130.2 PDF p.1「二元配置実験」、https://webdesk.jsa.or.jp/pdf/qc/md_4927.pdf
- 手法編マトリックス Ver.20150130.2 PDF p.2（二元配置実験、2級◎）、https://webdesk.jsa.or.jp/pdf/qc/md_4806.pdf
- `docs/syllabus-mapping.md` M115、`data/README.md`、`data/doe.csv`

## 学習範囲との照合

| 学習単位 | 公式項目・出典 | 級／要求水準 | 本文の証拠・充足度 |
|---|---|---|---|
| M115 | 2級レベル表「二元配置実験」、手法編マトリックスp.2同項目 | 2級◎ | 主効果・交互作用、均衡反復ありANOVA、反復なし加法仮定と交互作用/誤差の分離不能を説明。**充足** |

## 独立計算：反復あり

Pythonで`doe.csv`の全30行を条件別に読み、組合せ/周辺平均、平方和、平均平方、F比、F臨界値を再計算。

```python
import csv, collections
from scipy.stats import f
rows=list(csv.DictReader(open('data/doe.csv')))
D=collections.defaultdict(list)
for r in rows: D[(r['material'],r['condition'])].append(float(r['quality_score']))
A=['M1','M2']; B=['L','M','H']; rep=5
grand=sum(float(r['quality_score']) for r in rows)/30
am={i:sum(sum(D[i,j]) for j in B)/(3*rep) for i in A}
bm={j:sum(sum(D[i,j]) for i in A)/(2*rep) for j in B}
cm={k:sum(v)/rep for k,v in D.items()}
SA=3*rep*sum((v-grand)**2 for v in am.values())
SB=2*rep*sum((v-grand)**2 for v in bm.values())
SAB=rep*sum((cm[i,j]-am[i]-bm[j]+grand)**2 for i in A for j in B)
SE=sum((y-cm[k])**2 for k,ys in D.items() for y in ys)
```

- Each cell n=5. Cell means M1 L/M/H=72.886/75.696/75.220; M2=74.336/77.318/78.818. Marginal means M1=74.600667, M2=76.824000; L/M/H=73.611/76.507/77.019; grand mean75.712333. Table matches.
- M2−M1 difference by condition L/M/H=1.450/1.622/3.598. M1 M→H changes −0.476, M2 M→H +1.500; difference-in-differences=1.976. Interaction plot points match cell means; nonparallelism is described as a candidate, not alone proof.
- SS_A=37.0740833, SS_B=67.5447467, SS_AB=7.1233867, SS_E=12.4365200, SS_T=124.1787367. They sum to the total. Table rounding matches.
- df A/B/AB/error/total=1/2/2/24/29. MS values=37.0740833/33.7723733/3.5616933/.51818833; F=71.545577/65.173936/6.873357. Table values match.
- F(1,24) upper .05=4.2596773; F(2,24) upper .05=3.4028261. All three observed F statistics exceed their stated per-test thresholds. The article correctly notes no family-wise adjustment across three tests and interprets interaction before marginal means.
- Example additive fitted value for M1-L=74.6006667+73.611−75.7123333=72.4993334; residual vs 72.886 is .3866666. Its SS interaction contribution is 5×.3866666²≈.74756 (the article only calls it one contribution). Factor A SS formula evaluates 37.07408.

## 独立計算：反復なし

Extract `replicate==1` only; use additive-model two-way sums of squares, with residual SS combining interaction and pure error.

- Cell values M1 L/M/H=72.43/75.38/74.64 and M2=74.46/76.59/79.45: exact match.
- Grand mean=75.491667; A means74.150/76.833333; B means73.445/75.985/77.045.
- SS_A=10.8004167, SS_B=13.6901333, residual=3.5601333, total=28.0506833. df=1/2/2/5; MS_A=10.8004167, MS_B=6.8450667, MS_res=1.7800667; F_A=6.0674226, F_B=3.8453990. Table values match.
- F(1,2) upper .05=18.5128205; F(2,2) upper .05=19.0. Neither F exceeds its threshold under the additive model; article correctly warns this subset calculation cannot separate interaction from error and does not establish the full-data interaction is absent.
- Quiz1 df interaction=2, error=ab(r−1)=2×3×4=24. Quiz2 nonparallel lines only indicate a candidate, with uncertainty tested. Quiz3 no replication prevents separately estimating interaction and pure error. Keys 2,1,3 correct.

## 練習問題・問いかけ

All three questions are answerable and keys/explanations correct. The headings give topics/conditions but do not explicitly ask the learner to choose an answer; direct prompts would improve consistency.

## 発見した問題

### QC-055-001 — Suggestion：練習問題への明示的な問いかけ

- 箇所：練習問題1〜3
- 問題：見出しと選択肢のみで、質問文として選択を促す指示がない。
- 根拠：数値と理解は正しいが、問いかけで応答対象を明示できる。
- 修正案：問1「誤差自由度はいくつでしょうか」、問2「非平行な線から何が言えるでしょうか」、問3「反復なしで識別できないものはどれでしょうか」を追加。正答変更不要。

## 文章・図表・HTML所見

- 主効果と組合せごとの反応を区別し、交互作用を単なる線交差と混同しない。交互作用検出後に限界のある平均効果だけで条件を選ばない説明は適切。
- 反復ありの独立性・共通分散・正規誤差仮定を明記し、独立試作の仮定と測定反復を区別。
- 反復なしの残差の意味を加法性仮定に結び付け、交互作用と純誤差を別々に推定できないと説明。全表示値に重大な誤りなし。

## 未確認事項

- Blogger/MathJax/SVG表示と外部アイコン疎通。
- 架空DOEの実験単位が独立という現実的証拠、モデル残差の妥当性。記事はデータ生成条件の仮定として留保。
