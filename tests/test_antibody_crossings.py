import unittest
import numpy as np
from numpy.testing import assert_allclose
from hpv.parameters import waning as w
from hpv.visualization.antibodies import prepare_data, plot_antibodies


class AntibodyCrossingTests(unittest.TestCase):
    # Comprueba los ocho cruces del 1 % y las coordenadas de sus marcadores.
    def test_all_groups_cross_one_percent_in_study_months(self):
        data = prepare_data()
        self.assertEqual(set(data.curves.t_cross_months), set(w.GROUPS))
        for group in w.GROUPS:
            with self.subTest(group=group):
                peak = data.measurements.GTM[group][1 if group[0] in 'AB' else 0]
                k = data.curves.K_monthly[group]
                month = data.curves.t_cross_months[group]
                # El pico ocurre en el mes 7; el origen del calendario sigue siendo el mes 0.
                assert_allclose(month, 7 + np.log(100) / k, rtol=1e-13)
                assert_allclose(peak * np.exp(-k * (month - 7)),
                                data.curves.protect.alpha1[group], rtol=1e-13)
                fig = plot_antibodies(data, group)
                markers = [line for line in fig.axes[0].lines if line.get_gid() == 'crossing']
                self.assertEqual(len(markers), 1)
                assert_allclose(markers[0].get_xdata(), [month, month])
                fig.clear()
