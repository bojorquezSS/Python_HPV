from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Original Tr0 diagnostics: MATLAB snapshots, Decimal/Fraction and analytic references."""
from bisect import bisect_right
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from hpv.data import original_dataset,recalculate
from hpv.utils.metrics import series_metrics
from hpv.models.tr0.initial_conditions import COMPARTMENTS,Tr0InitialConditions,initial_conditions
from hpv.models.tr0.parameters import BetaMode,parameters_2022
from hpv.models.tr0.simulation import SimulationResult
from hpv.models.tr0.diagnostics import (
    disease_free_equilibrium_matlab,reproduction_number_matlab,compartment_metrics,
    death_indicator_matlab,accumulated_deaths_matlab,cancer_incidence_matlab,
    stochastic_statistics_matlab,ensemble_statistics_matlab,diagnose_matlab,
)

FIXTURE=ROOT/"tests/fixtures/tr0"
SOURCE=(FIXTURE/"F_Paso6_calcular_R0.m.txt").read_text(encoding="utf-8-sig")

def decimal_dfe_and_r0(p,x):
    """Evaluate literal DFE and R0 expressions read from original MATLAB source."""
    source=re.sub(r"%[^\n]*","",SOURCE).replace("...","").replace("\n"," ")
    env={name:Decimal.from_float(float(value)) for name,value in {
        "betaF":p.beta_f,"betaM":p.beta_m,"gamma":p.gamma_f,"eV":p.eV,
        "dF":p.dF,"dM":p.dM,"kF":p.kF,"kM":p.kM,"bF":p.bF,"bM":p.bM,
        "prC":p.prC,"N0F":x.N0F,"N0M":x.N0M}.items()}
    with localcontext() as context:
        context.prec=80
        for name in ("Sf","Vf","Sm","Vm","Nf","Nm"):
            expression=re.search(r"\b"+name+r"\s*=\s*(.*?);",source,re.S).group(1)
            expression=expression.replace(".*","*").replace("./","/")
            env[name]=eval(expression,{"__builtins__":{}},env)
        expression=re.search(r"R0\s*=\s*sqrt\(\s*(.*?)\s*\);",source,re.S).group(1)
        expression=expression.replace(".*","*").replace("./","/")
        radicand=eval(expression,{"__builtins__":{}},env)
        return {name:float(env[name]) for name in ("Sf","Vf","Sm","Vm","Nf","Nm")},float(radicand.sqrt())

def rational_trapezoids(times,values):
    """Exact rational quadrature, no NumPy integration."""
    t=[Fraction(float(v)) for v in times]
    y=[Fraction(float(v)) for v in values]
    return float(sum((b-a)*(u+v)/2 for a,b,u,v in zip(t,t[1:],y,y[1:])))

def rational_annual(times,flows):
    t=[Fraction(float(v)) for v in times]
    y=[Fraction(float(v)) for v in flows]
    result=[]
    for year in range(int(times[-1]//1)):
        a,b=Fraction(year),Fraction(year+1)
        nodes=[a]+[v for v in t if a<v<b]+[b]
        sampled=[]
        for point in nodes:
            index=bisect_right(t,point)-1
            if point==t[-1]:sampled.append(y[-1]);continue
            sampled.append(y[index]+(y[index+1]-y[index])*(point-t[index])/(t[index+1]-t[index]))
        area=sum((v-u)*(yu+yv)/2 for u,v,yu,yv in zip(nodes,nodes[1:],sampled,sampled[1:]))
        result.append(float(area*100000))
    return result

class GeneralMetricsTests(unittest.TestCase):
    def test_signed_difference_relative_fold_and_extrema(self):
        values=np.array([[4.,0.,-2.],[8.,1.,3.],[2.,2.,-1.]])
        result=series_metrics(values,value_unit="persons")
        epsilon=Fraction(float(np.finfo(float).eps))
        expected=[]
        for column in values.T:
            start,end=Fraction(float(column[0])),Fraction(float(column[-1]))
            denominator=max(start,epsilon)
            expected.append([float(end-start),float((end-start)/denominator),float(end/denominator)])
        assert_array_equal(result.abs_change,np.array(expected)[:,0])
        assert_array_equal(result.rel_change,np.array(expected)[:,1])
        assert_array_equal(result.fold,np.array(expected)[:,2])
        assert_array_equal(result.minimum,[2,0,-2])
        assert_array_equal(result.maximum,[8,2,3])
        self.assertEqual(result.abs_change[0],-2)  # "absolute change" is signed.
        self.assertEqual(result.rel_change[0],-.5)  # Not -50.
        self.assertEqual(result.units["rel_change"],"1")
        self.assertEqual(result.units["abs_change"],"persons")

    def test_vector_single_sample_shapes_and_independence(self):
        result=series_metrics([2,1])
        self.assertIsInstance(result.abs_change,float)
        self.assertEqual(result.fold,.5)
        single=series_metrics([0])
        self.assertEqual(single.rel_change,0)
        self.assertEqual(single.fold,0)
        values=np.array([[2,3],[1,4]],float);before=values.copy()
        result=series_metrics(values)
        result.x0[0]=-99
        assert_array_equal(values,before)
        self.assertEqual(result.xfin.shape,(2,))

    def test_custom_epsilon_and_rejected_structures(self):
        result=series_metrics([[0,-1],[1,2]],epsilon=.5)
        assert_array_equal(result.rel_change,[2,6])
        for values in ([],np.empty((3,0)),np.ones((2,2,2)),[np.nan],[np.inf]):
            with self.assertRaises(ValueError):series_metrics(values)
        for epsilon in (0,-1,np.nan,np.inf):
            with self.assertRaises(ValueError):series_metrics([1,2],epsilon=epsilon)

class Tr0DiagnosticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.general=recalculate(original_dataset())
        cls.initial=initial_conditions(cls.general)
        cls.p=parameters_2022(cls.general,cls.initial)
        cls.saved=loadmat(FIXTURE/"BD_param.mat",simplify_cells=True)
        cls.result=SimulationResult(
            np.array(cls.saved["nM"]["t"],copy=True),
            np.column_stack([cls.saved["M"][name] for name in COMPARTMENTS]),
            np.array([]),cls.p,cls.initial,
        )  # No simulation: saved dW are unavailable and not needed for diagnostics.

    def manufactured(self,t,infected,cf=None):
        states=np.tile(self.initial.state,(len(t),1))
        states[:,2]=infected
        if cf is not None:states[:,4]=cf
        return replace(self.result,t=np.array(t,float),states=states)

    def test_original_sources_and_existing_modules_unchanged(self):
        m=json.loads((ROOT/"tests/fixtures/tr0_diagnostics/manifest.json").read_text())
        for name,digest in m["unchanged_python"].items():
            assert_source_hash(self,ROOT/name,digest)
        for name,digest in m["new_python"].items():
            assert_source_hash(self,ROOT/name,digest)
        original=json.loads((ROOT/m["matlab_manifest"]).read_text())
        for name,record in original["files"].items():
            self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])
            self.assertEqual(hashlib.sha256(Path(record["source"]).read_bytes()).hexdigest(),record["sha256"])

    def test_saved_matlab_all_available_endpoint_metrics(self):
        metrics=compartment_metrics(self.result)
        fields=("abs_change","rel_change","fold","x0","xfin")
        suffixes=("abs_change","rel_change","Fold","0","fin")
        count=0
        for name in COMPARTMENTS:
            for field,suffix in zip(fields,suffixes):
                key=name+"_"+suffix
                if key in self.saved:
                    assert_allclose(getattr(metrics[name],field),self.saved[key],rtol=1e-14,atol=1e-30)
                    count+=1
        self.assertEqual(count,20)
        self.assertEqual(set(metrics),set(COMPARTMENTS))

    def test_r0_and_deaths_against_saved_matlab(self):
        self.assertEqual(reproduction_number_matlab(self.p,self.initial),self.saved["R0"])
        assert_allclose(accumulated_deaths_matlab(self.result),self.saved["deltaD"],rtol=1e-14,atol=1e-18)

    def test_dfe_and_r0_all_scenarios_and_beta_modes_source_decimal(self):
        for mode in BetaMode:
            for case in range(7):
                with self.subTest(mode=mode,case=case):
                    p=parameters_2022(self.general,self.initial,beta_mode=mode,case=case)
                    expected,r0=decimal_dfe_and_r0(p,self.initial)
                    dfe=disease_free_equilibrium_matlab(p,self.initial)
                    for name,value in expected.items():
                        assert_allclose(getattr(dfe,name),value,rtol=1e-15,atol=0)
                    assert_allclose(reproduction_number_matlab(p,self.initial),r0,rtol=1e-15,atol=0)
                    self.assertEqual(dfe.state.shape,(9,))
                    assert_array_equal(dfe.state[[2,3,4,7,8]],np.zeros(5))
                    self.assertEqual(dfe.metadata.units,"normalized persons (dimensionless)")

    def test_original_r0_omits_gamma_m_and_handles_singular_values(self):
        baseline=reproduction_number_matlab(self.p,self.initial)
        self.assertEqual(reproduction_number_matlab(replace(self.p,gamma_m=100),self.initial),baseline)
        singular=disease_free_equilibrium_matlab(replace(self.p,dF=0),self.initial)
        self.assertTrue(np.isinf(singular.Sf))
        self.assertTrue(np.isnan(singular.Vf))
        imaginary=reproduction_number_matlab(replace(self.p,beta_f=-self.p.beta_f),self.initial)
        self.assertIsInstance(imaginary,complex)
        self.assertGreater(imaginary.imag,0)

    def test_death_quadrature_independent_if_and_sign_preserved(self):
        t=[0,.3,1,2]
        infected=np.array([.1,.2,.3,.1])
        expected=rational_trapezoids(t,(self.p.dc-self.p.dF)*infected)
        assert_allclose(death_indicator_matlab(t,infected,self.p.dc,self.p.dF),expected,rtol=1e-15)
        result=self.manufactured(t,infected,cf=[100,200,300,400])
        self.assertEqual(accumulated_deaths_matlab(result),
                         accumulated_deaths_matlab(replace(result,states=result.states*np.array([1,1,1,1,0,1,1,1,1]))))
        self.assertLess(death_indicator_matlab(t,infected,0,1),0)
        self.assertEqual(death_indicator_matlab([0],[1],1,0),0)

    def test_death_original_truncation_and_matrix_dimensions(self):
        t=np.array([0,1,2,3])
        matrix=np.array([[1,2],[2,4],[3,6]],float)
        actual=death_indicator_matlab(t[:,None],matrix,1,0)
        assert_array_equal(actual,[4,8])
        self.assertEqual(death_indicator_matlab([0,1],[1,2,100],1,0),1.5)
        self.assertEqual(actual.shape,(2,))

    def test_cancer_flow_and_annual_interpolation_analytic(self):
        t=np.array([0,.4,1.3,2.2,2.7])
        result=self.manufactured(t,.01+.002*t)
        indicator=cancer_incidence_matlab(result)
        assert_array_equal(indicator.years,[0,1])
        assert_allclose(indicator.flow,self.p.prC*(.01+.002*t),rtol=0,atol=0)
        expected=[self.p.prC*(.01+.002*(year+.5))*100000 for year in (0,1)]
        assert_allclose(indicator.annual_cases_100k,expected,rtol=1e-15)
        self.assertEqual(indicator.metadata["flow"].units,"normalized persons/year")
        self.assertEqual(indicator.metadata["annual_cases_100k"].units,"cases/100000 initial women")

    def test_saved_path_annual_integrals_rational_reference_not_matlab_export(self):
        indicator=cancer_incidence_matlab(self.result)
        expected=rational_annual(self.result.t,indicator.flow)
        assert_allclose(indicator.annual_cases_100k,expected,rtol=2e-15,atol=1e-30)
        self.assertEqual(indicator.annual_cases_100k.shape,(25,))
        self.assertEqual(indicator.years[-1],24)

    def test_annual_partial_year_and_missing_support_conventions(self):
        short=cancer_incidence_matlab(self.manufactured([0,.3,.8],[1,1,1]))
        self.assertEqual(short.annual_cases_100k.shape,(0,))
        missing=cancer_incidence_matlab(self.manufactured([.2,.8,1.2],[1,1,1]))
        self.assertTrue(np.isnan(missing.annual_cases_100k[0]))
        negative=cancer_incidence_matlab(self.manufactured([0,.3,1.1],[-1,-1,-1]))
        self.assertLess(negative.annual_cases_100k[0],0)

    def test_statistics_hand_computed_percentiles_and_negativity(self):
        cf=np.array([[0,0,0,0],[3,-1,1,2],[4,1,2,3]],float)
        before=cf.copy()
        stats=stochastic_statistics_matlab(cf,[0,1,2])
        assert_allclose(stats.mean,[0,1.25,2.5],rtol=0,atol=0)
        assert_allclose(stats.p025,[0,-.85,1.075],rtol=1e-15,atol=1e-15)
        assert_allclose(stats.p975,[0,2.925,3.925],rtol=1e-15,atol=1e-15)
        assert_array_equal(stats.negative_trajectories,[False,True,False,False])
        self.assertEqual(stats.negative_count,1)
        self.assertEqual(stats.negative_percent,25)
        self.assertEqual(stats.minimum,-1)
        self.assertEqual(stats.metadata["negative_percent"].units,"percent")
        assert_array_equal(cf,before)

    def test_statistics_original_100_paths_percentile_positions(self):
        samples=np.array([np.arange(100,0,-1),np.zeros(100)],float)
        stats=stochastic_statistics_matlab(samples,[0,1])
        assert_allclose(stats.p025,[float(Fraction(139,40)),0],rtol=1e-15,atol=0)
        assert_allclose(stats.p975,[float(Fraction(3901,40)),0],rtol=1e-15,atol=0)
        assert_array_equal(stats.mean,[50.5,0])
        self.assertEqual(stats.trajectory_count,100)
        two=stochastic_statistics_matlab([[-2,2]],[0])
        assert_allclose(two.p025,[-1.9]);assert_allclose(two.p975,[1.9])

    def test_ensemble_adapter_same_configuration_and_alignment(self):
        first=self.manufactured([0,1,2],[1,1,1],[0,1,2])
        second=self.manufactured([0,1,2],[1,1,1],[0,2,4])
        result=ensemble_statistics_matlab([first,second])
        assert_array_equal(result.mean,[0,1.5,3])
        second.states[:,4]=99
        assert_array_equal(result.mean,[0,1.5,3])
        for paths in ([first],[first,replace(first,t=np.array([0,.5,2]))],
                      [first,replace(first,parameters=replace(self.p,sigma=.1))]):
            with self.assertRaises(ValueError):ensemble_statistics_matlab(paths)

    def test_units_no_mutation_io_rng_or_simulator_calls(self):
        before=deepcopy(self.result)
        from hpv.models.tr0 import simulation,equations
        rng=np.random.get_state()
        with patch.object(simulation,"simulate",side_effect=AssertionError("Simulation")), \
             patch.object(simulation,"euler_maruyama_step",side_effect=AssertionError("Integrator")), \
             patch.object(equations,"drift",side_effect=AssertionError("Equations")), \
             patch("numpy.random.default_rng",side_effect=AssertionError("RNG")), \
             patch("builtins.open",side_effect=AssertionError("I/O")):
            report=diagnose_matlab(self.result)
            statistics=ensemble_statistics_matlab([self.result,self.result])
        assert_array_equal(self.result.states,before.states)
        assert_array_equal(self.result.t,before.t)
        self.assertEqual(self.result.parameters,before.parameters)
        after=np.random.get_state()
        assert_array_equal(rng[1],after[1]);self.assertEqual(rng[2:],after[2:])
        self.assertEqual(report.metadata["R0"].units,"1")
        self.assertEqual(report.metrics["If"].units["rel_change"],"1")
        self.assertEqual(report.metadata["accumulated_deaths"].units,"normalized persons (dimensionless)")
        self.assertEqual(statistics.mean.shape,self.result.t.shape)

    def test_invalid_input_shapes_and_time_axes(self):
        for result in (replace(self.result,states=np.zeros((3,9))),
                       replace(self.result,t=np.zeros(251)),
                       replace(self.result,t=np.full(251,np.nan))):
            with self.assertRaises(ValueError):diagnose_matlab(result)
        for values,times in ((np.zeros((3,1)),[0,1,2]),(np.zeros((3,0)),[0,1,2]),
                             (np.ones((2,2)),[0]),(np.full((2,2),np.nan),[0,1])):
            with self.assertRaises(ValueError):stochastic_statistics_matlab(values,times)
        with self.assertRaises(ValueError):death_indicator_matlab([],[],1,0)
