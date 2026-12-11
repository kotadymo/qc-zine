# 第067話 Phase 1 検証記録

- 記事番号：067
- 記事タイトル：【QC検定】実験計画・相関・回帰の総合演習｜最適なレシピを決めよう！【067】
- 検証対象コミット：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- 検証日：2026-12-11
- 対象：記事全文、`data/regression.csv`、`data/doe.csv`、`data/confirmation.csv`、`data/final_summary.csv` と `data/items.csv`、図表、3問
- Phase 1。記事・Gitは変更していない。

## 参照資料と公式範囲

- JSA「QC検定 各級のレベルと内容」2級レベル表 md_4927.pdf p.1：相関分析、単回帰分析、実験計画法の考え方、二元配置実験を掲載。
- JSA 手法編マトリックス md_4806.pdf p.1「相関分析」：相関係数は1級◎、2級◎、3級◎*。p.2「実験計画法」：実験計画法の考え方・一元配置・二元配置は1級・2級◎。p.2「単回帰分析」：単回帰式の推定、分散分析は1級・2級◎、2級の回帰診断は残差の検討。
- `docs/syllabus-mapping.md` M081（相関係数）、M110（単回帰式の推定）、M113（実験計画の考え方）、M115（二元配置実験）。公式PDFの版、凡例の意味、取得日は `docs/reviews/sources.md`（Ver.20150130.2、2026-12-11）。データ辞書と区分は `data/README.md`。

| 学習単位／公式項目 | 級・要求水準 | 本文の証拠・充足度 |
|---|---|---|
| M081／相関係数 | 2級表 p.1。手法編p.1で1級・2級◎、3級◎* | 30観測から相関係数を示し、観測上の関連として解釈。交絡、層別、非線形の可能性に注意し、因果と区別。充足。 |
| M110／単回帰式の推定 | 2級表 p.1。手法編p.2で1級・2級◎ | 最小二乗の傾き・切片・決定係数・範囲内予測を示し、範囲外外挿と因果解釈を戒める。残差・ライン・実施順の確認を案内。総合回の復習として充足。 |
| M113／実験計画の考え方 | 2級表 p.1。手法編p.2で1級・2級◎ | 反復、無作為化、局所管理の役割を説明し、CSVにないブロックを作り上げない。充足。 |
| M115／二元配置実験 | 2級表 p.1。手法編p.2で1級・2級◎ | 2×3実験の全セル平均、交互作用図、反復ありANOVA表と交互作用の解釈を提示。個別比較の多重性にも触れ、充足。 |

独立確認比較はM091で学んだWelch法、まとめ回の内容として復習しており、独立試料の条件を明示。記事の主題は2級相当で、1級固有の応答曲面法・重回帰等を本編の必須内容と誤認させない。

## 独立検算

以下は元CSVを直接再読込し、相関・最小二乗回帰、2×3セル平均と固定効果ANOVA、Welch比較、最終改善集計を独立に再計算した。既存のグラフ生成スクリプトは根拠にしていない。

```python
import csv, numpy as np
from collections import defaultdict
from scipy import stats

R = list(csv.DictReader(open('data/regression.csv')))
x = np.array([float(r['temperature_index']) for r in R])
y = np.array([float(r['quality_score']) for r in R])
b1 = ((x-x.mean())*(y-y.mean())).sum()/((x-x.mean())**2).sum()
b0 = y.mean()-b1*x.mean()
r = np.corrcoef(x,y)[0,1]
R2 = 1-((y-(b0+b1*x))**2).sum()/((y-y.mean())**2).sum()
print(x.min(), x.max(), r, b0, b1, R2, b0+b1*30)

D = list(csv.DictReader(open('data/doe.csv')))
g = defaultdict(list)
for q in D: g[(q['material'],q['condition'])].append(float(q['quality_score']))
A, B, n = ['M1','M2'], ['L','M','H'], 5
grand = np.mean([v for cell in g.values() for v in cell])
ma = {a: np.mean([v for (aa,b),vs in g.items() if aa==a for v in vs]) for a in A}
mb = {b: np.mean([v for (a,bb),vs in g.items() if bb==b for v in vs]) for b in B}
SSA = len(B)*n*sum((ma[a]-grand)**2 for a in A)
SSB = len(A)*n*sum((mb[b]-grand)**2 for b in B)
SSAB = n*sum((np.mean(g[a,b])-ma[a]-mb[b]+grand)**2 for a in A for b in B)
SSE = sum(((np.array(v)-np.mean(v))**2).sum() for v in g.values())
print({k:np.mean(v) for k,v in g.items()}, SSA, SSB, SSAB, SSE,
      SSA/(SSE/24), (SSB/2)/(SSE/24), (SSAB/2)/(SSE/24), stats.f.ppf(.95,2,24))

C = defaultdict(list)
for q in csv.DictReader(open('data/confirmation.csv')):
    C[q['condition']].append(float(q['quality_score']))
a,b = np.array(C['reference']),np.array(C['candidate'])
v1,v2 = a.var(ddof=1),b.var(ddof=1)
se = np.sqrt(v1/len(a)+v2/len(b))
t = (b.mean()-a.mean())/se
df = (v1/len(a)+v2/len(b))**2/((v1/len(a))**2/(len(a)-1)+(v2/len(b))**2/(len(b)-1))
crit = stats.t.ppf(.975,19)
print(a.mean(),v1,b.mean(),v2,b.mean()-a.mean(),se,t,df,
      (b.mean()-a.mean()-crit*se,b.mean()-a.mean()+crit*se))

I = list(csv.DictReader(open('data/items.csv')))
for phase in ('baseline','final'):
    q=[z for z in I if z['phase']==phase]
    w=np.array([float(z['weight_g']) for z in q])
    print(phase,len(q),sum(int(z['nonconforming']) for z in q),
          sum(int(z['defect_count']) for z in q),w.mean(),w.std(ddof=1))
```

実行結果（丸め前の出力を適宜整形）：

```text
regression: x range 28.05–31.75; r=-0.8039777165; intercept=106.22631436; slope=-1.20353692; R²=0.64638017; yhat(x=30)=70.12020687
DOE cell means: M1-L 72.886, M1-M 75.696, M1-H 75.220, M2-L 74.336, M2-M 77.318, M2-H 78.818
ANOVA SS A=37.07408333, B=67.54474667, AB=7.12338667, error=12.43652; F A=71.545577, B=65.173936, AB=6.873357; F(.95;2,24)=3.402826
confirmation: reference mean=74.335, var=0.8996636364; candidate mean=77.7825, var=0.4529659091; delta=3.4475, SE=0.3357366956, t=10.26846349, df=19.8365993; df=19 critical=2.093024; CI=[2.744795,4.150205]
final_summary.csv / raw items: baseline n=600, nonconforming=132, defects=151, mean=99.961833g, sample SD=0.951878g; final n=600, nonconforming=40, defects=40, mean=100.032367g, sample SD=0.475689g
```

全て記事の表示値と一致し、通常の丸め範囲。回帰の予測x=30は観測範囲内。DOEのセル平均差MからHはM1で−0.476、M2で+1.500と記事通り。交互作用F=6.873>3.403で5%棄却、主効果Fも同じ分母自由度で棄却。誤差自由度24、全体29も30点の完全反復2×3設計に整合。交互作用があるため主効果だけで全組合せ差を断言せず、多重性を案内している。

確認実験はWelchの独立二標本法。本文の保守的近似は自由度を19に切り下げ、両側95%係数2.093を用いるため、区間[2.745,4.150]点は正しい。t値は十分大きく平均差0を棄却。事後に持ち出した2点目安を正式な事前基準扱いせず、`confirmation.csv`に材料・工程条件がないのでM2-Hと結びつけない点も正確。

`final_summary.csv`は`items.csv`から再集計した値と一致。総合SDはライン混合の標本SDで、群内SDと混同してCpに使わないという注意も妥当。相関/回帰、DOE、確認試験、最終改善でファイル間の識別情報がないことを適切に扱い、候補レシピを最終改善の原因と断定していない。

## 図表・本文・練習問題

- 回帰散布図は30点を含み、直線端は回帰係数からx=28.05〜31.75を描いたものと整合。縦横目盛・軸名称に単位誤表示なし。指標と条件L/M/Hを同一尺度に接続しないとの留保あり。
- 交互作用図の六点はセル平均を正しい縦軸縮尺で描画し、条件を等間隔のカテゴリとして示す。本文・凡例と一致。
- 比較表・確認試験表・最終集計表は元データ・再計算と整合。データが架空教材であることを明記。
- 練習問題1：相関だけで因果・範囲外採用をしない選択肢2が正解。2：材料と条件の効果が異なる状況は交互作用、正解1。3：信頼区間は個品の改善保証ではなく母平均差の推定、条件同一性等を別に確認する選択肢3が正解。選択肢と解説はいずれも正しい。数値問題はなく、全て本文で解答可能。
- 練習問題3問とも見出しは状況・テーマを提示しているが、直接的な問いかけがない。

## 発見事項

### QC-067-001 — Suggestion：全練習問題に明示的な設問文を加える

- 箇所：練習問題1〜3の見出し。
- 根拠：各見出しが名詞句・状況記述で終わり、どの選択肢を選ぶかを直接尋ねていない。選択肢から意図と正答は明確で、解答キー変更は不要。
- 修正案：各見出しを「次のうち適切な行動はどれですか」「該当する考え方はどれですか」等の明示的な質問にする。

## 総合判定・未確認事項

**PASS（Suggestion 1件）**。公式範囲、回帰・ANOVA・Welch数値、表・SVG、独立確認の条件、最終改善集計、3問の解答に誤りなし。仮説と探索・確認・量産の区別、因果解釈の留保も一貫している。物語構成・キャラクターの役割は維持され、初心者向けの段階的な説明である。

- Bloggerでの表示、MathJax、外部アイコンURLは未確認。
- ブラウザーでのHTMLレンダリング・スクリーンリーダー確認は未実施。
