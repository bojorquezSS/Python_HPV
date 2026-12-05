from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Tr0: saved MATLAB references and independent evaluation of source expressions."""
from dataclasses import replace
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hpv.data import original_dataset, recalculate
from hpv.models.tr0.initial_conditions import COMPARTMENTS, initial_conditions
from hpv.models.tr0.parameters import BetaMode, parameters_2022, adjust_beta_for_tr0
from hpv.models.tr0.vaccination import vaccination_scenario, coverage_to_rate
from hpv.models.tr0.equations import drift, diffusion, population_totals
from hpv.models.tr0.simulation import simulate, simulate_scenarios, euler_maruyama_step

FIXTURE = Path(__file__).parent / "fixtures/tr0"
SOURCE = (FIXTURE / "modTr0.m.txt").read_text(encoding="utf-8-sig")
EXPRESSIONS = {}
for name in COMPARTMENTS:
    match = re.search(r"\b"+name+r"\(n\+1\)\s*=\s*(.*?);", SOURCE)
    if match is None:
        raise AssertionError("Missing MATLAB update: "+name)
    EXPRESSIONS[name] = re.sub(r"\b(\w+)\(n\)",r"\1",match.group(1))

def source_update(state, p, initial, step, dW):
    """Evaluate MATLAB's literal update expressions, in Decimal at caller precision.

    No production drift/integrator is called. All nine formulas are read directly
    from the frozen original; this is not a newly executed MATLAB trajectory.
    """
    number = lambda v: v if isinstance(v,Decimal) else Decimal.from_float(float(v))
    env = {name:number(v) for name,v in zip(COMPARTMENTS,state)}
    aliases = {"betaF":"beta_f","betaM":"beta_m","gammaF":"gamma_f","gammaM":"gamma_m",
               "kf":"kF","km":"kM","bF":"bF","bM":"bM","dF":"dF","dM":"dM",
               "prC":"prC","dc":"dc","eV":"eV","sigma":"sigma"}
    env.update({key:number(getattr(p,value)) for key,value in aliases.items()})
    env.update(N0F=number(initial.N0F),N0M=number(initial.N0M),delta=number(step),W=number(dW))
    env["NfH"] = env["Cf"]
    env["Nf"] = env["Sf"]+env["Vf"]+env["If"]+env["Rf"]+env["NfH"]
    env["Nm"] = env["Sm"]+env["Vm"]+env["Im"]+env["Rm"]
    return [eval(EXPRESSIONS[name],{"__builtins__":{}},env) for name in COMPARTMENTS]

def decimal_trajectory(p, initial, increments, step=0.1):
    with localcontext() as context:
        context.prec=80
        current=[Decimal.from_float(float(v)) for v in initial.state]
        rows=[[float(v) for v in current]]
        for dW in increments:
            current=source_update(current,p,initial,step,dW)
            rows.append([float(v) for v in current])
    return np.array(rows)

class Tr0Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.general=recalculate(original_dataset())
        cls.initial=initial_conditions(cls.general)
        cls.params=parameters_2022(cls.general,cls.initial,sigma=0)
        cls.saved=loadmat(FIXTURE/"BD_param.mat",simplify_cells=True)

    def test_reference_and_existing_module_integrity(self):
        manifest=json.loads((FIXTURE/"manifest.json").read_text())
        for name,record in manifest["files"].items():
            self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])
            path=Path(record["source"])
            self.assertTrue(path.is_file(),str(path))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record["sha256"])
        root=Path(__file__).resolve().parents[1]
        for name,digest in manifest["unchanged_python"].items():
            utilities=json.loads((Path(__file__).parent/"fixtures/utils/manifest.json").read_text(encoding="utf-8"))
            if name in utilities["python"]:
                change=utilities["python"][name]
                self.assertEqual(digest,change["before_sha256"])
                digest=change["after_sha256"]
            assert_source_hash(self,root/name,digest)

    def test_initial_conditions_all_matlab_fields_and_order(self):
        self.assertEqual(COMPARTMENTS,("Sf","Vf","If","Rf","Cf","Sm","Vm","Im","Rm"))
        for name,expected in self.saved["X0"].items():
            self.assertEqual(getattr(self.initial,name),expected)
        self.assertAlmostEqual(sum(self.initial.state[:5]),1)
        self.assertAlmostEqual(sum(self.initial.state[5:]),1)
        self.assertEqual(self.initial.V0F,0)
        self.assertEqual(self.initial.V0M,0)
        original=self.initial.state
        original[0]=-1
        self.assertGreater(self.initial.state[0],0)

    def test_original_parameters_all_saved_fields(self):
        actual=parameters_2022(self.general,self.initial)
        for name,value in self.saved["param"].items():
            self.assertEqual(getattr(actual,name),value)
        self.assertEqual(actual.beta_mode,BetaMode.MATLAB_REPRODUCTION)
        self.assertEqual(actual.beta_f,actual.incidence_f)
        self.assertEqual(actual.beta_m,actual.incidence_m)
        self.assertEqual(actual.as_model_parameters().model_name,"Tr0")
        self.assertEqual(actual.metadata["beta_f"].units,"year^-1")

    def test_beta_transform_and_initial_flows(self):
        adjusted=parameters_2022(self.general,self.initial,beta_mode="tr0_calculated",sigma=0)
        assert_allclose([adjusted.beta_f,adjusted.beta_m],
                        [0.011974104524132447,0.037129457846656673],rtol=1e-15,atol=0)
        x=self.initial
        self.assertAlmostEqual(adjusted.beta_f*(x.I0M/x.N0M)*x.S0F,adjusted.incidence_f,places=18)
        self.assertAlmostEqual(adjusted.beta_m*(x.I0F/x.N0F)*x.S0M,adjusted.incidence_m,places=18)
        self.assertEqual(adjusted.incidence_f,self.params.incidence_f)
        self.assertEqual(self.general.at_year(2022).pf["incidence_f"],self.params.incidence_f)
        other=replace(x,S0F=x.S0F/2)
        beta=adjust_beta_for_tr0(adjusted.incidence_f,adjusted.incidence_m,initial=other)
        self.assertEqual(beta[0],2*adjusted.beta_f)

    def test_seven_scenarios_match_matlab_source_and_decimal_conversion(self):
        source=(FIXTURE/"F_Set_EsqVac.m.txt").read_text(encoding="utf-8-sig")
        for case in range(7):
            body=re.search(r"case\s+"+str(case)+r"\b(.*?)(?=\bcase\s+\d|otherwise)",source,re.S).group(1)
            clean_body=re.sub(r"%[^\n]*","",body)
            clean=re.search(r"cV\s*=\s*\[(.*?)\]",clean_body,re.S).group(1)
            coverages=[float(v) for v in re.findall(r"\d+(?:\.\d+)?",clean)]
            scenario=vaccination_scenario(case, vaccination_population="poblacion_total")
            assert_array_equal([scenario.coverage_f,scenario.coverage_m],coverages)
            with localcontext() as context:
                context.prec=80
                expected=[float(-(Decimal(1)-Decimal.from_float(c)).ln()) for c in coverages]
            assert_allclose([scenario.kF,scenario.kM],expected,rtol=1e-15,atol=0)
        assert_array_equal(coverage_to_rate([0,0]),[0,0])

    def test_all_nine_derivatives_against_source_decimal_nonzero_vaccinated(self):
        state=np.array([.6,.1,.02,.03,.005,.65,.08,.03,.04])
        for mode in BetaMode:
            p=parameters_2022(self.general,self.initial,case=4,beta_mode=mode,sigma=0)
            with localcontext() as context:
                context.prec=80
                updated=source_update(state,p,self.initial,1,0)
                expected=np.array([float(v-Decimal.from_float(float(x))) for v,x in zip(updated,state)])
            assert_allclose(drift(state,p,self.initial),expected,rtol=2e-15,atol=1e-17)
            self.assertEqual(drift(state,p,self.initial).shape,(9,))

    def test_one_step_matches_source_with_explicit_noise(self):
        p=parameters_2022(self.general,self.initial,case=6)
        state=np.array([.6,.1,.02,.03,.005,.65,.08,.03,.04])
        with localcontext() as context:
            context.prec=80
            expected=np.array([float(v) for v in source_update(state,p,self.initial,.1,.2)])
        assert_allclose(euler_maruyama_step(state,p,self.initial,.1,.2),expected,rtol=2e-15,atol=1e-17)
        noise=diffusion(state,p)
        self.assertEqual(np.count_nonzero(noise),1)
        self.assertEqual(noise[4],p.sigma*state[4])

    def test_saved_matlab_trajectory_all_nonstochastic_updates(self):
        M=self.saved["M"]
        states=np.column_stack([M[name] for name in COMPARTMENTS])
        # Saved path is stochastic, not the sigma=0 reference. Evaluate the eight
        # drift-only updates at its actual states; do not recycle inferred noise.
        keep=[0,1,2,3,5,6,7,8]
        predicted=np.array([euler_maruyama_step(x,self.params,self.initial,.1,0) for x in states[:-1]])
        assert_allclose(predicted[:,keep],states[1:,keep],rtol=2e-15,atol=1e-30)
        outputs,_=simulate(self.params,self.initial,brownian_increments=np.zeros(250)).matlab_outputs()
        self.assertEqual(set(outputs),set(M))
        for row,x in enumerate(states):
            nf,nm=population_totals(x)
            assert_allclose([nf,nm],[M["Nf"][row],M["Nm"][row]],rtol=2e-15,atol=1e-16)

    def test_deterministic_all_cases_both_modes_full_decimal_reference(self):
        for mode in BetaMode:
            for case in range(7):
                with self.subTest(mode=mode,case=case):
                    p=parameters_2022(self.general,self.initial,case=case,beta_mode=mode,sigma=0)
                    actual=simulate(p,self.initial,brownian_increments=np.zeros(250))
                    expected=decimal_trajectory(p,self.initial,np.zeros(250))
                    assert_allclose(actual.states,expected,rtol=5e-13,atol=1e-30)
                    self.assertEqual(actual.states.shape,(251,9))
                    self.assertEqual(actual.t[0],0)
                    self.assertEqual(actual.t[-1],25)

    def test_stochastic_explicit_increments_full_decimal_reference(self):
        increments=np.resize(np.array([-.25,.125,.5,-.375]),250)
        for mode in BetaMode:
            p=parameters_2022(self.general,self.initial,case=4,beta_mode=mode,sigma=.1)
            actual=simulate(p,self.initial,brownian_increments=increments)
            expected=decimal_trajectory(p,self.initial,increments)
            assert_allclose(actual.states,expected,rtol=5e-13,atol=1e-30)
            repeated=simulate(p,self.initial,brownian_increments=increments)
            assert_array_equal(actual.states,repeated.states)
            assert_array_equal(increments,actual.brownian_increments)

    def test_no_positivity_clipping(self):
        p=parameters_2022(self.general,self.initial)
        actual=simulate(p,self.initial,duration=.1,brownian_increments=[-1e6])
        self.assertLess(actual.states[-1,4],0)

    def test_rng_scaling_consumption_and_input_independence(self):
        rng=np.random.default_rng(123)
        actual=simulate(self.params,self.initial,rng=rng)
        reference=np.random.default_rng(123)
        assert_array_equal(actual.brownian_increments,reference.standard_normal(250)*np.sqrt(.1))
        self.assertEqual(rng.standard_normal(),reference.standard_normal())
        assert_array_equal(actual.states,simulate(self.params,self.initial,brownian_increments=np.ones(250)).states)
        increments=np.zeros(250)
        actual=simulate(self.params,self.initial,brownian_increments=increments)
        increments[:]=99
        assert_array_equal(actual.brownian_increments,np.zeros(250))

    def test_scenarios_independent_calls(self):
        increments={case:np.zeros(250) for case in range(7)}
        cases=simulate_scenarios(self.general,sigma=0,brownian_increments=increments)
        self.assertEqual(set(cases),set(range(7)))
        for case,result in cases.items():
            p=parameters_2022(self.general,self.initial,case=case,sigma=0)
            assert_array_equal(result.states,simulate(p,self.initial,brownian_increments=np.zeros(250)).states)
        cases[0].states[0,0]=-1
        self.assertGreater(cases[1].states[0,0],0)
        self.assertGreater(self.initial.state[0],0)

    def test_central_input_changes_propagate_without_copied_data(self):
        data=original_dataset()
        data.original_data["sicam"]["casos_HPV_f"]*=2
        data.constants["initial_conditions"]["CI_If"]*=2
        data.constants["initial_conditions"]["prevalence_C_100k"]*=2
        general=recalculate(data)
        initial=initial_conditions(general)
        p=parameters_2022(general,initial)
        self.assertEqual(p.incidence_f,2*self.params.incidence_f)
        self.assertEqual(initial.I0F,2*self.initial.I0F)
        self.assertEqual(initial.C0F,2*self.initial.C0F)
        self.assertEqual(initial.V0F,0)

    def test_production_runs_without_reference_file_access(self):
        with patch("builtins.open",side_effect=AssertionError("File read")), \
             patch.object(Path,"open",side_effect=AssertionError("File read")), \
             patch("scipy.io.loadmat",side_effect=AssertionError("MAT read")):
            general=recalculate(original_dataset())
            initial=initial_conditions(general)
            p=parameters_2022(general,initial,sigma=0)
            actual=simulate(p,initial,brownian_increments=np.zeros(250))
        self.assertTrue(np.all(np.isfinite(actual.states)))

    def test_invalid_inputs_are_rejected(self):
        for case in (-1,7,1.5,True):
            with self.assertRaises(ValueError):vaccination_scenario(case)
        for coverage in (-.1,1,np.nan):
            with self.assertRaises(ValueError):coverage_to_rate(coverage)
        for T in (0,-1,np.nan):
            with self.assertRaises(ValueError):coverage_to_rate(.5,T)
        with self.assertRaises(ValueError):parameters_2022(self.general,self.initial,beta_mode="unknown")
        with self.assertRaises(ValueError):adjust_beta_for_tr0(.1,.1,initial=replace(self.initial,I0F=0))
        with self.assertRaises(ValueError):drift(np.zeros(9),self.params,self.initial)
        with self.assertRaises(ValueError):drift(np.ones((9,1)),self.params,self.initial)
        for kwargs in ({"step":0},{"duration":-.1},{"duration":.15},
                       {"brownian_increments":np.zeros(249)},
                       {"brownian_increments":np.zeros((250,1))},
                       {"brownian_increments":np.full(250,np.nan)},
                       {"brownian_increments":np.zeros(250),"rng":np.random.default_rng(1)}):
            with self.subTest(kwargs=list(kwargs)),self.assertRaises(ValueError):
                simulate(self.params,self.initial,**kwargs)
        with self.assertRaises(ValueError):
            simulate_scenarios(self.general,brownian_increments={0:np.zeros(250)})
