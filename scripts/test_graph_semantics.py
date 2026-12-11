"""Regression checks for graph meaning, not just PNG file integrity."""
import unittest

import numpy as np
from matplotlib.colors import to_rgba
from matplotlib.patches import Wedge

import generate_all_qc_graphs as graphs


class GraphSemanticsTests(unittest.TestCase):
    def test_episode_013_uses_rates_and_defect_counts(self):
        fig = graphs.comparison()
        try:
            rate_ax, composition_ax = fig.axes
            expected_rates = graphs.rates("baseline")
            bars = rate_ax.patches
            self.assertEqual([round(p.get_height(), 1) for p in bars],
                             [round(x, 1) for x in expected_rates])
            np.testing.assert_allclose(expected_rates, [15.0, 32.5, 18.5])
            self.assertEqual(rate_ax.get_ylabel(), "不適合品率（%）")
            self.assertEqual(rate_ax.get_title(), "ライン別不適合品率")
            self.assertEqual([tick.get_text() for tick in rate_ax.get_xticklabels()],
                             list("ABC"))

            expected_counts = graphs.counts("baseline")
            wedges = [p for p in composition_ax.patches if isinstance(p, Wedge)]
            self.assertEqual(len(wedges), len(graphs.LABELS))
            np.testing.assert_allclose([w.theta2-w.theta1 for w in wedges],
                                       expected_counts / expected_counts.sum() * 360,
                                       atol=1e-4)
            np.testing.assert_array_equal(expected_counts, [67, 38, 21, 16, 9])
            self.assertEqual(sum(expected_counts), 151)
            self.assertEqual(composition_ax.get_title(), "不適合151件の種類別構成")
            text = [t.get_text() for t in composition_ax.texts]
            self.assertTrue(all(label in text for label in graphs.LABELS))
        finally:
            graphs.plt.close(fig)

    def test_episode_038_highlights_observation_28_in_both_charts(self):
        weights = graphs.num("spc_individual", "weight_g")
        chart_functions = (graphs.mr, graphs.individual)
        for make_chart in chart_functions:
            with self.subTest(chart=make_chart.__name__):
                fig = make_chart()
                try:
                    ax = fig.axes[0]
                    legend_labels = [t.get_text() for t in fig.legends[0].get_texts()]
                    self.assertIn("第28点（限界内）", legend_labels)
                    blue = to_rgba(graphs.BLUE)
                    highlighted = [collection for collection in ax.collections
                                   if len(collection.get_facecolor())
                                   and np.allclose(collection.get_facecolor()[0], blue,
                                                   atol=0.01)]
                    self.assertEqual(len(highlighted), 1)
                    point = highlighted[0].get_offsets()
                    self.assertEqual(point.shape, (1, 2))
                    self.assertEqual(point[0, 0], 28)
                    if make_chart.__name__ == "individual":
                        value = weights[27]
                        self.assertEqual(point[0, 1], value)
                        cl = weights[:25].mean()
                        mrbar = np.abs(np.diff(weights[:25])).mean()
                        self.assertLess(abs(value-cl), 2.66*mrbar)
                    else:
                        value = abs(weights[27]-weights[26])
                        self.assertEqual(point[0, 1], value)
                        mrbar = np.abs(np.diff(weights[:25])).mean()
                        self.assertLess(value, 3.267*mrbar)
                finally:
                    graphs.plt.close(fig)


if __name__ == "__main__":
    unittest.main()
