# 第033話 Phase 3 独立レビュー

- 対象：`blog/posts/033-qc-variance-ratio.html`
- 基準：`1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Phase 1：`docs/reviews/verification/033-verification.md`
- Phase 2：`docs/reviews/revisions/033-revision.md`
- 判定：**PASS**
- レビュー日：2026-12-11

## 確認結果

- 基準版と現行版を比較し、管理状態および全3問への明示的な問いかけ追加を確認。選択内容は明瞭で、正答キー1、2、3と選択肢・解説は整合している。
- `data/test_weights.csv` を独立再集計。ind_A/ind_Bは各24件、不偏分散0.60322319/0.43566957、比1.38458877、df=(23,23)、等裾両側p=0.44119152、95%比区間[0.59896369,3.20067161]。unequal_B/unequal_Aはn=22/18、不偏分散1.05584675/0.12919118、比8.17274664、df=(21,17)、p=0.00005588、95%区間[3.14338897,20.29524540]。記事値に一致。
- F検定と比の区間の独立正規標本条件、分子・分母自由度の順序、非棄却と等分散の証明の区別を確認した。事前の検定方向と等裾両側検定の記述も正しい。
- JSAの2級レベル表および手法編マトリックスの二母分散比の検定・推定と照合し、説明内容は要求範囲に沿う。

## 検証

`python3 scripts/validate_articles.py --episode 33`：Articles 1、Questions 3、Characters 3701、Errors 0、Warnings 0。

Blogger上の数式・SVG描画と外部アイコン配信、教材データにおける正規性・独立性は未確認。記事はこれらを適用条件として明記している。
