"""Recompute QC article reference values from frozen CSVs.

Uses the data reader only. No chart generator or values derived from its output
are used. Values are for comparison with article claims at the stated precision.
"""

from collections import defaultdict
from math import comb, exp, prod, sqrt
from statistics import mean, stdev, variance
from typing import NamedTuple

from scipy import stats

from validate_datasets import read

Z95 = stats.norm.ppf(0.975)
FLAGS = ("underweight", "overweight", "crack", "deformation", "packaging")


class Limits(NamedTuple):
    lower: float
    center: float
    upper: float


def group_by(records, *columns):
    groups = defaultdict(list)
    for row in records:
        groups[tuple(row[key] for key in columns)].append(row)
    return groups


def values(rows, column):
    return [float(row[column]) for row in rows]


def report(label, **results):
    def format_value(result):
        if isinstance(result, (list, tuple)):
            return "[" + ", ".join(map(format_value, result)) + "]"
        return f"{result:.9g}" if isinstance(result, float) else str(result)

    print(label, "|", " | ".join(f"{key}={format_value(result)}" for key, result in results.items()))


def descriptive(items):
    for (phase,), rows in group_by(items, "phase").items():
        counts = [sum(values(rows, flag)) for flag in FLAGS]
        n = len(rows)
        k = sum(values(rows, "nonconforming"))
        defects = sum(counts)
        report("008–009,012,014,022–024,064,068–070 " + phase,
               n=n, nonconforming=int(k), defects=int(defects), rate=k/n, categories=counts)
        ordered = sorted(zip(FLAGS, counts), key=lambda pair: -pair[1])
        report("009,064 " + phase, order=[key for key, _ in ordered],
               cumulative=[sum(v for _, v in ordered[:i])/defects for i in range(1, len(FLAGS)+1)])
        for (line,), sample in sorted(group_by(rows, "line").items()):
            w = values(sample, "weight_g")
            report(f"022–028,064,070 {phase}/{line}", n=len(w), avg=mean(w),
                   variance=variance(w), sd=stdev(w), se=stdev(w)/sqrt(len(w)),
                   nonconforming=int(sum(values(sample, "nonconforming"))))
    report("024–027 theoretical", normal_outside_2sd=2*stats.norm.sf(2),
           binomial_10_p01=[comb(10, k)*.1**k*.9**(10-k) for k in range(4)],
           poisson_mean1=stats.poisson.pmf([0, 1, 2], 1).tolist(),
           t_975_df5_10_30=[stats.t.ppf(.975, df) for df in (5, 10, 30)])


def mean_tests():
    groups = {key: values(rows, "weight_g")
              for (key,), rows in group_by(read("test_weights"), "group").items()}
    sample = groups["mean"]
    result = stats.ttest_1samp(sample, popmean=100)
    report("029–030 one mean", n=len(sample), avg=mean(sample), sd=stdev(sample),
           t=result.statistic, df=result.df, p=result.pvalue, ci=result.confidence_interval())
    sample = groups["variance"]
    df = len(sample)-1
    ss = df*variance(sample)
    q = ss/.64
    lo, hi = stats.chi2.ppf([.025, .975], df)
    report("031 one variance", avg=mean(sample), ss=ss, variance=variance(sample),
           chi_square=q, df=df, p=2*min(stats.chi2.cdf(q, df), stats.chi2.sf(q, df)),
           critical=[lo, hi], ci=[ss/hi, ss/lo])
    for a, b, equal_var in (("ind_A", "ind_B", True), ("unequal_A", "unequal_B", False)):
        x, y = groups[a], groups[b]
        test = stats.ttest_ind(x, y, equal_var=equal_var)
        report(f"032 {a}/{b}", n=[len(x), len(y)], avg=[mean(x), mean(y)],
               variance=[variance(x), variance(y)], t=test.statistic,
               df=test.df, p=test.pvalue, ci=test.confidence_interval())
        # Episode 033 fixes A/B for the pooled example and B/A for the second.
        if not equal_var:
            x, y = y, x
        ratio = variance(x)/variance(y)
        f = stats.f(len(x)-1, len(y)-1)
        lo, hi = f.ppf([.025, .975])
        report(f"033 {a}/{b} dataset", ratio=ratio, df=[len(x)-1, len(y)-1],
               critical=[lo, hi], p=2*min(f.cdf(ratio), f.sf(ratio)), ci=[ratio/hi, ratio/lo])
    pairs = read("test_paired")
    after = values(pairs, "after_g")
    before = values(pairs, "before_g")
    test = stats.ttest_rel(after, before)
    report("032 paired after-minus-before", delta=mean(b-a for a, b in zip(before, after)),
           t=test.statistic, df=test.df, p=test.pvalue, ci=test.confidence_interval())


def compare_counts(label, n1, n2, k1, k2, *, poisson):
    p1, p2 = k1/n1, k2/n2
    pooled = (k1+k2)/(n1+n2)
    delta = p1-p2
    if poisson:
        null_se = sqrt(pooled*(1/n1+1/n2))
        estimated_se = sqrt(k1/n1**2+k2/n2**2)
    else:
        null_se = sqrt(pooled*(1-pooled)*(1/n1+1/n2))
        estimated_se = sqrt(p1*(1-p1)/n1+p2*(1-p2)/n2)
    z = delta/null_se
    margin = Z95*estimated_se
    report(label, rates=[p1, p2], difference=delta, z=z,
           p=2*stats.norm.sf(abs(z)), ci=[delta-margin, delta+margin])


def count_tests(items):
    before, after = read("test_counts")
    n = int(after["inspected"])
    k = int(after["nonconforming"])
    count = int(after["defect_count"])
    exposure = int(after["exposure_units"])
    p0 = .10
    mean_count = .15*exposure
    margin = Z95*sqrt(count)/exposure
    report("034 one proportion after trial", p_hat=k/n,
           z=(k-n*p0)/sqrt(n*p0*(1-p0)),
           wilson=stats.binomtest(k, n).proportion_ci(method="wilson"))
    report("034,065 one count rate after trial", rate=count/exposure,
           z=(count-mean_count)/sqrt(mean_count), ci=[count/exposure-margin, count/exposure+margin])
    for poisson, denom, key in ((False, "inspected", "nonconforming"),
                                (True, "exposure_units", "defect_count")):
        compare_counts(f"034,065 trial {key}",
                       int(before[denom]), int(after[denom]), int(before[key]), int(after[key]),
                       poisson=poisson)
        by_phase = group_by(items, "phase")
        x, y = by_phase[("baseline",)], by_phase[("final",)]
        compare_counts(f"065,069 final {key} (illustrative model)",
                       len(x), len(y), sum(values(x, key)), sum(values(y, key)), poisson=poisson)
    table = [values([row], "packaging_ok")+values([row], "packaging_ng")
             for row in read("test_contingency")]
    chi2, p, df, expected = stats.chi2_contingency(table, correction=False)
    report("035 Pearson independence test", expected=expected.tolist(), chi_square=chi2, df=df, p=p)
    report("070 zero out-of-weight-spec illustrative exact upper bound",
           upper=1-.05**(1/len(y)))


def process_monitoring():
    by_phase = group_by(read("spc_weights"), "phase")
    for (phase,), rows in by_phase.items():
        groups = [values(sub, "weight_g") for sub in group_by(rows, "group").values()]
        center = mean(map(mean, groups))
        r = mean(max(g)-min(g) for g in groups)
        s = mean(map(stdev, groups))
        sigma = r/2.326
        report(f"036–042,066 {phase} group size 5", center=center, avg_range=r, avg_sd=s,
               xbar_R=Limits(center-.577*r, center, center+.577*r),
               R=Limits(0, r, 2.114*r), xbar_s=Limits(center-1.427*s, center, center+1.427*s),
               s=Limits(0, s, 2.089*s), within_sd=sigma, cp=4/(6*sigma),
               cpk=min(102-center, center-98)/(3*sigma),
               sample_outside_spec=sum(not 98 <= w <= 102 for g in groups for w in g),
               group_17_avg=mean(groups[16]))
    individual = values(read("spc_individual"), "weight_g")
    reference = individual[:25]
    mr = mean(abs(b-a) for a, b in zip(reference, reference[1:]))
    center = mean(reference)
    report("038 individual reference", X=Limits(center-2.66*mr, center, center+2.66*mr),
           MR=Limits(0, mr, 3.267*mr), point_28=individual[27])
    for (mode,), rows in group_by(read("spc_counts"), "mode").items():
        n = sum(values(rows, "inspected"))
        p = sum(values(rows, "nonconforming"))/n
        u = sum(values(rows, "defect_count"))/n
        report(f"039–040 {mode}", p_center=p, u_center=u)
        for size in sorted({int(r["inspected"]) for r in rows}):
            p_width, u_width = 3*sqrt(p*(1-p)/size), 3*sqrt(u/size)
            report(f"039–040 {mode} inspected={size}",
                   p_limits=Limits(max(0, p-p_width), p, min(1, p+p_width)),
                   u_limits=Limits(max(0, u-u_width), u, u+u_width))
            if mode == "fixed":
                c_width, np_width = 3*sqrt(u*size), 3*sqrt(size*p*(1-p))
                report("039–040 fixed counts", np_limits=Limits(max(0, p*size-np_width),
                       p*size, min(size, p*size+np_width)),
                       c_limits=Limits(max(0, u*size-c_width), u*size, u*size+c_width))


def inspection():
    sample = values(read("inspection"), "weight_g")
    report("043–045,066 inspection lot", n=len(sample), mean=mean(sample), sd=stdev(sample),
           min=min(sample), max=max(sample), outside=sum(not 98 <= x <= 102 for x in sample),
           min_stat=mean(sample)-2*stdev(sample), max_stat=mean(sample)+2*stdev(sample))
    report("044 OC endpoint probabilities", p=[.01, .10],
           n50_c2=stats.binom.cdf(2, 50, [.01, .10]).tolist(),
           n100_c2=stats.binom.cdf(2, 100, [.01, .10]).tolist())
    a, b = stats.norm.isf([.01, .10])
    z_beta, z_alpha = stats.norm.ppf([.90, .95])
    report("045 theoretical known sigma", required_n=((z_alpha+z_beta)/(a-b))**2,
           k_min=b+z_beta/sqrt(8), k_max=a-z_alpha/sqrt(8))
    for (gauge,), rows in group_by(read("measurement"), "gauge").items():
        error = [float(r["observed_g"])-float(r["reference_g"]) for r in rows]
        groups = group_by(rows, "reference_id").values()
        within = [values(sub, "observed_g") for sub in groups]
        df = sum(len(sub)-1 for sub in within)
        repeat_sd = sqrt(sum((len(sub)-1)*variance(sub) for sub in within)/df)
        report(f"046 gauge {gauge}", bias=mean(error), repeat_sd=repeat_sd, df=df)


def regression_and_experiments():
    rows = read("regression")
    x = values(rows, "temperature_index")
    for column in ("quality_score", "defect_count"):
        y = values(rows, column)
        model = stats.linregress(x, y)
        predicted = [model.intercept+model.slope*t for t in x]
        ss_res = sum((a-b)**2 for a, b in zip(y, predicted))
        ss_total = variance(y)*(len(y)-1)
        ss_reg = ss_total-ss_res
        report(f"010,050–052,056,067 regression {column}", r=model.rvalue,
               slope=model.slope, intercept=model.intercept, r_squared=model.rvalue**2,
               ss=[ss_total, ss_reg, ss_res], F=ss_reg/(ss_res/(len(x)-2)), p=model.pvalue)
    for (line,), sub in group_by(rows, "line").items():
        report(f"050 line {line}", r=stats.pearsonr(values(sub, "temperature_index"),
                                                    values(sub, "quality_score")).statistic)
    doe = read("doe")
    m1 = [r for r in doe if r["material"] == "M1"]
    group_values = [values(r, "quality_score") for r in group_by(m1, "condition").values()]
    test = stats.f_oneway(*group_values)
    grand_m1 = mean(values(m1, "quality_score"))
    ss_within = sum((len(group)-1)*variance(group) for group in group_values)
    ss_between = sum(len(group)*(mean(group)-grand_m1)**2 for group in group_values)
    report("054 one-way ANOVA M1", means=list(map(mean, group_values)),
           ss=[ss_between, ss_within, ss_between+ss_within],
           df=[len(group_values)-1, len(m1)-len(group_values), len(m1)-1],
           F=test.statistic, p=test.pvalue)
    for selected in (doe, [r for r in doe if r["replicate"] == "1"]):
        grand = mean(values(selected, "quality_score"))
        cells = group_by(selected, "material", "condition")
        means = {key: mean(values(v, "quality_score")) for key, v in cells.items()}
        a = {key: mean(values(v, "quality_score")) for (key,), v in group_by(selected, "material").items()}
        b = {key: mean(values(v, "quality_score")) for (key,), v in group_by(selected, "condition").items()}
        reps = len(next(iter(cells.values())))
        ss_a = len(b)*reps*sum((v-grand)**2 for v in a.values())
        ss_b = len(a)*reps*sum((v-grand)**2 for v in b.values())
        ss_ab = reps*sum((v-a[i]-b[j]+grand)**2 for (i, j), v in means.items())
        ss_error = sum((float(r["quality_score"])-means[key])**2 for key, sub in cells.items() for r in sub)
        df_a, df_b = len(a)-1, len(b)-1
        df_ab, df_within = df_a*df_b, len(cells)*(reps-1)
        if df_within:
            ms_error = ss_error/df_within
            df = [df_a, df_b, df_ab, df_within]
            ratios = [ss_a/df_a/ms_error, ss_b/df_b/ms_error, ss_ab/df_ab/ms_error]
            p_values = [stats.f.sf(ratio, df_num, df_within)
                        for ratio, df_num in zip(ratios, df)]
        else:
            # With no independent repeat, lack of additivity and random error
            # cannot be estimated separately. Ratios assume an additive model.
            ms_error = ss_ab/df_ab
            df = [df_a, df_b, df_ab]
            ratios = [ss_a/df_a/ms_error, ss_b/df_b/ms_error]
            p_values = [stats.f.sf(ratio, df_num, df_ab)
                        for ratio, df_num in zip(ratios, df)]
        report(f"055,067 two-way ANOVA repeats={reps}",
               cells={str(key): round(v, 6) for key, v in sorted(means.items())},
               ss_a=ss_a, ss_b=ss_b, ss_interaction_or_additive_residual=ss_ab,
               ss_within=ss_error, df=df, F=ratios, p=p_values)
    confirmation = group_by(read("confirmation"), "condition")
    candidate = values(confirmation[("candidate",)], "quality_score")
    reference = values(confirmation[("reference",)], "quality_score")
    trial = stats.ttest_ind(candidate, reference, equal_var=False)
    report("056,067 confirmation", means=[mean(candidate), mean(reference)],
           difference=mean(candidate)-mean(reference), t=trial.statistic, df=trial.df, ci=trial.confidence_interval())


def reliability():
    baseline_models = {}
    for (phase, equipment), rows in sorted(group_by(read("reliability"), "phase", "equipment").items()):
        uptime = sum(values(rows, "operating_h"))
        downtime = sum(values(rows, "repair_h"))
        failures = sum(values(rows, "failure"))
        rate = failures/uptime
        if phase == "baseline":
            baseline_models[equipment] = exp(-24*rate)
        report(f"057–059 {phase}/{equipment}", uptime=uptime, failures=failures,
               mtbf=uptime/failures, mttr=downtime/failures, rate=rate,
               model_R24=exp(-24*rate), observed_availability=uptime/(uptime+downtime))
    wrapper = baseline_models.pop("wrapper")
    other_stations = prod(baseline_models.values())
    report("058 24-hour independent exponential models",
           series=other_stations*wrapper, wrapper_parallel=1-(1-wrapper)**2,
           series_with_wrapper_parallel=other_stations*(1-(1-wrapper)**2))


def main():
    items = read("items")
    descriptive(items)
    mean_tests()
    count_tests(items)
    process_monitoring()
    inspection()
    regression_and_experiments()
    reliability()


if __name__ == "__main__":
    main()
