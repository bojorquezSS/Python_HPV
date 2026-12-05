from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Independent rational flow balances, adapter/CI/forcing tests; no simulations."""
from dataclasses import replace
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import unittest
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.data import original_dataset, recalculate
from hpv.models.tr6 import (COMPARTMENTS, Tr6Parameters, adapt_parameters,
                            initial_conditions, derivatives, rhs, OmegaSelection, select_omega)

# Verifica la formulacion corregida de HPV y CC en Tr6.
def flow_reference(state, p):
    # Independent stoichiometric assembly using exact rational arithmetic.
    x = list(map(lambda v:F(str(v)),state))
    a = {k:F(str(v)) for k,v in vars(p).items()}
    total_f, total_m = sum(x[:6]), sum(x[6:])
    eps=F(1,2**52)
    nf,nm=max(total_f,eps),max(total_m,eps)
    out=[F(0) for _ in x]
    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def transfer(i,j,value):
        out[i]-=value
        out[j]+=value
    out[0]+=a["A_f"]; out[6]+=a["A_m"]
    lf=a["beta_f"]*x[7]/nm
    lm=a["beta_m"]*(x[2]+x[3]+x[4])/nf
    transfer(0,1,a["k_f"]*x[0])
    transfer(1,0,a["omega"]*x[1])
    transfer(0,2,lf*x[0])
    transfer(1,2,lf*(1-a["eV"])*x[1])
    transfer(2,0,a["gamma_f"]*x[2])
    transfer(2,3,a["PL"]*x[2])
    transfer(3,2,a["r_I"]*x[3])
    transfer(3,4,a["PH"]*x[3])
    transfer(4,3,a["r_L"]*x[4])
    transfer(4,5,a["PrC"]*x[4])
    transfer(6,7,lm*x[6])
    transfer(7,6,a["gamma_m"]*x[7])
    for i in range(5):out[i]-=a["J_df"]*x[i]
    out[5]-=a["J_d"]*x[5]
    for i in (6,7):out[i]-=a["J_dm"]*x[i]
    return np.array(list(map(float,out)))

class Tr6Tests(unittest.TestCase):
    # Prepara entradas centrales para HPV y CC.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset())
        # Explicit synthetic data, not biological calibration or old MATLAB data.
        cls.p=Tr6Parameters(.03,.04,.02,.01,.015,.2,.3,.4,
                           .7,1.3,.32,.22,.93,.5,.8,.1,.07)
        cls.x=np.array([.6,.1,.12,.08,.06,.04,.8,.2])

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_source_snapshot(self):
        folder=Path(__file__).parent/"fixtures/tr6"
        m=json.loads((folder/"manifest.json").read_text())
        for name,record in m["matlab"].items():
            for path in (Path(record["path"]),folder/(name+".txt")):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record["sha256"])
        root=Path(__file__).resolve().parents[1]
        for name,digest in m["unchanged_python"].items():
            assert_source_hash(self,root/name,digest)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_all_eight_derivatives_rational_reference(self):
        actual=derivatives(self.x,self.p)
        self.assertEqual(actual.shape,(8,))
        assert_allclose(actual,flow_reference(self.x,self.p),rtol=2e-14,atol=2e-16)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_population_balances(self):
        d=derivatives(self.x,self.p)
        expected_f=self.p.A_f-self.p.J_df*sum(self.x[:5])-self.p.J_d*self.x[5]
        self.assertAlmostEqual(sum(d[:6]),expected_f)
        self.assertAlmostEqual(sum(d[6:]),self.p.A_m-self.p.J_dm*sum(self.x[6:]))

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_each_compartment_and_protection_extremes(self):
        for index in range(8):
            x=np.zeros(8); x[index]=.25
            for efficacy in (0.,1.):
                p=replace(self.p,eV=efficacy)
                assert_allclose(derivatives(x,p),flow_reference(x,p),rtol=3e-14,atol=1e-16)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_zero_negative_populations_and_direct_outflows(self):
        for x in (np.zeros(8),-self.x,self.x*1e-18):
            assert_allclose(derivatives(x,self.p),flow_reference(x,self.p),rtol=3e-14,atol=1e-16)
        negative=replace(self.p,J_d=-.02,J_df=-.01,J_dm=-.015)
        self.assertFalse(np.array_equal(derivatives(self.x,self.p),derivatives(self.x,negative)))

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_pending_and_invalid_derivative_inputs(self):
        for name in ("beta_f","beta_m","k_f","omega"):
            with self.assertRaisesRegex(ValueError,"Pending"):
                derivatives(self.x,replace(self.p,**{name:None}))
        for x in (np.ones(9),np.ones((8,1)),[np.nan]*8):
            with self.assertRaises(ValueError):derivatives(x,self.p)
        with self.assertRaises(ValueError):derivatives(self.x,replace(self.p,PL=np.inf))

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_adapter_all_years_and_compositions(self):
        a=adapt_parameters(self.g)
        for t in range(25):
            q=a.at_time(t); y=self.g.at_year(2016+t)
            self.assertEqual(q.A_f,y.pf["Af"])
            self.assertEqual(q.A_m,y.pm["Am"])
            self.assertEqual(q.J_d,y.pf["d"])
            self.assertEqual(q.J_df,y.pf["df"])
            self.assertEqual(q.J_dm,y.pm["dm"])
            for name in ("PL","PH","PrC"):self.assertEqual(getattr(q,name),y.pf[name])
            self.assertIsNone(q.beta_f); self.assertIsNone(q.beta_m); self.assertIsNone(q.k_f)
            self.assertAlmostEqual(q.J_d-(y.pf["mfAs"]-y.pf["mCAs"]),y.pf["muC"])
        self.assertEqual(a.at_time(0).r_I,self.g.progression.pf["rL"])
        self.assertEqual(a.at_time(0).r_L,self.g.progression.pf["rH"])
        assert_array_equal(a.incidence_f,self.g.projections.pf["incidence_f"])
        assert_array_equal(a.incidence_m,self.g.projections.pm["incidence_m"])

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_interpolation_extrapolation_and_previous(self):
        sequence=np.arange(25,dtype=float)
        a=adapt_parameters(self.g,beta_f=sequence,beta_m=2*sequence,beta_source="synthetic",
                           k_f=sequence,vaccination_source="synthetic",
                           omega_selection=OmegaSelection("A16",.01,"central","group"))
        for t in (-1.,0.,.5,1.,23.5,24.,25.):
            p=a.at_time(t)
            self.assertAlmostEqual(p.beta_f,t)
            self.assertAlmostEqual(p.beta_m,2*t)
            self.assertEqual(p.k_f,float(np.clip(np.floor(t),0,24)))
            assert_array_equal(rhs(t,self.x,a),derivatives(self.x,p))
        for t in (np.nan,np.inf):
            with self.assertRaises(ValueError):a.at_time(t)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_initial_order_scale_and_central_values(self):
        ci=initial_conditions(self.g)
        self.assertEqual(COMPARTMENTS,("Sf","Vf","If","L","H","Cf","Sm","Im"))
        self.assertEqual(ci.year,2016)
        self.assertEqual(ci.units,"normalized persons")
        self.assertEqual((ci.N0F,ci.N0M),(1.,1.))
        expected=self.g.initial_conditions.CI[[0,1,2,3,4,5,6,8]]
        assert_allclose(ci.state,expected,rtol=0,atol=2e-16)
        self.assertGreater(ci.state[1],0)
        self.assertAlmostEqual(sum(ci.state[:6]),ci.N0F)
        self.assertAlmostEqual(sum(ci.state[6:]),ci.N0M)
        x=ci.state; x[:]=0
        self.assertGreater(ci.state.sum(),0)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_missing_initial_data_not_silently_zeroed(self):
        import copy
        g=copy.deepcopy(self.g); del g.initial_conditions.pf["CI_L"]
        with self.assertRaises(KeyError):initial_conditions(g)
        g=copy.deepcopy(self.g); g.initial_conditions.pf["CI_L"]=2.
        with self.assertRaises(ValueError):initial_conditions(g)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_input_change_propagation_and_no_mutation(self):
        data=original_dataset()
        data.constants["progression"]["rL"]=.41
        g=recalculate(data)
        self.assertEqual(adapt_parameters(g).at_time(0).r_I,.41)
        a=adapt_parameters(self.g)
        a.values["A_f"][0]=999
        self.assertNotEqual(self.g.demography.pf["Af"][0],999)
        before=self.x.copy()
        derivatives(self.x,self.p)
        assert_array_equal(self.x,before)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_explicit_inputs_provenance_and_units(self):
        a=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="synthetic unit test",
                           k_f=.1,vaccination_source="explicit test")
        self.assertEqual(a.metadata["units"]["eV"],"dimensionless")
        self.assertEqual(a.metadata["units"]["J_d"],"year^-1")
        self.assertEqual(a.metadata["beta_f"].source,"synthetic unit test")
        for args in ({"beta_f":.5},{"k_f":.1},
                     {"beta_f":[.5,.8],"beta_source":"test"}):
            with self.assertRaises(ValueError):adapt_parameters(self.g,**args)


    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_pending_omega_and_explicit_selection(self):
        pending=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="test",
                                 k_f=.1,vaccination_source="test")
        self.assertIsNone(pending.at_time(0).omega)
        self.assertIsNone(pending.omega_selection)
        with self.assertRaisesRegex(ValueError,"omega"):
            rhs(0,self.x,pending)
        selection=OmegaSelection("A16",.01,"central","group")
        a=adapt_parameters(self.g,omega_selection=selection)
        self.assertEqual(a.omega_selection,selection)
        self.assertEqual(a.at_time(0).omega,self.g.waning.omega_annual["A16"][0])
        self.assertEqual(a.at_time(24).omega,a.at_time(0).omega)
        self.assertEqual(a.metadata["omega"].units,"year^-1")
        self.assertIn("waning.omega_annual.A16",a.metadata["omega"].notes)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_all_group_thresholds_variants_and_annual_units(self):
        # Independent formula verifies reading annual rather than monthly/K.
        for group in self.g.fit.K_monthly:
            for index,alpha in enumerate(self.g.waning.alpha):
                for variant,factor in (("low",.9),("central",1.),("high",1.1)):
                    with self.subTest(group=group,alpha=alpha,variant=variant):
                        value,meta=select_omega(self.g,OmegaSelection(group,float(alpha),variant,"group"))
                        expected=12*self.g.fit.K_monthly[group]/np.log(1/alpha)*factor
                        self.assertAlmostEqual(value,expected,places=14)
                        self.assertEqual(meta.units,"year^-1")
                        if variant=="central":
                            self.assertAlmostEqual(value,12*self.g.waning.omega_monthly[group][index])
                            self.assertAlmostEqual(value,1/self.g.waning.t_star_years[group][index])

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_matrix_branch_matches_corrected_genotype_values(self):
        matrices={"A16":("Omega_Mujeres_HPV16",0),"B16":("Omega_Mujeres_HPV16",2),
                  "A18":("Omega_Mujeres_HPV18",0),"B18":("Omega_Mujeres_HPV18",2),
                  "C16":("Omega_Ninnas_HPV16",0),"D16":("Omega_Ninnas_HPV16",2),
                  "C18":("Omega_Ninnas_HPV18",0),"D18":("Omega_Ninnas_HPV18",2)}
        for group,(matrix,row) in matrices.items():
            for i,alpha in enumerate(self.g.waning.alpha):
                for j,variant in enumerate(("low","central","high")):
                    value,meta=select_omega(self.g,OmegaSelection(group,float(alpha),variant,"matlab_matrix"))
                    self.assertEqual(value,self.g.waning.matrices_annual[matrix][row+i,j])
                    self.assertIn(matrix,meta.notes)
        for group in ("B18","D18"):
            matrix,_=select_omega(self.g,OmegaSelection(group,.01,"central","matlab_matrix"))
            direct,_=select_omega(self.g,OmegaSelection(group,.01,"central","group"))
            self.assertEqual(matrix,self.g.waning.omega_annual[group][0])
            self.assertEqual(matrix,direct)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_invalid_omega_selection(self):
        choices=(OmegaSelection("X",.01,"central","group"),
                 OmegaSelection("A16",.02,"central","group"),
                 OmegaSelection("A16",.01,"automatic","group"),
                 OmegaSelection("A16",.01,"central","monthly"),
                 OmegaSelection("A16",np.nan,"central","group"),
                 OmegaSelection("A16",True,"central","group"),
                 {"group":"A16"})
        for selection in choices:
            with self.subTest(selection=selection):
                with self.assertRaises(ValueError):select_omega(self.g,selection)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_omega_transfer_only_affects_female_susceptible_vaccinated(self):
        base=derivatives(self.x,replace(self.p,omega=0))
        actual=derivatives(self.x,self.p)
        expected=np.zeros(8)
        expected[0]=self.p.omega*self.x[1]
        expected[1]=-expected[0]
        assert_allclose(actual-base,expected,atol=3e-17,rtol=1e-14)
        self.assertAlmostEqual(sum(actual[:6]),sum(base[:6]))
        x=self.x.copy(); x[1]=0
        assert_array_equal(derivatives(x,self.p),derivatives(x,replace(self.p,omega=0)))

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_omega_zero_recovers_tr4_equations_without_runtime_dependency(self):
        from hpv.models.tr4 import Tr4Parameters, derivatives as tr4
        args={k:v for k,v in vars(self.p).items() if k!="omega"}
        assert_array_equal(derivatives(self.x,replace(self.p,omega=0)),tr4(self.x,Tr4Parameters(**args)))
        root=Path(__file__).resolve().parents[1]
        for path in (root/"src/hpv/models/tr6").glob("*.py"):
            content=path.read_text(encoding="utf-8")
            self.assertNotIn("hpv.models.tr4",content)
            self.assertNotIn("hpv.models.tr0",content)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_waning_input_changes_propagate_and_old_snapshot_is_independent(self):
        selection=OmegaSelection("B16",.01,"central","group")
        before=adapt_parameters(self.g,omega_selection=selection)
        inputs=original_dataset()
        inputs.original_data["fit_titers"]["B16"][0]*=1.2
        updated=recalculate(inputs)
        after=adapt_parameters(updated,omega_selection=selection)
        self.assertNotEqual(before.at_time(0).omega,after.at_time(0).omega)
        self.assertEqual(after.at_time(0).omega,updated.waning.omega_annual["B16"][0])
        assert_array_equal(before.incidence_f,after.incidence_f)
        selected=before.at_time(0).omega
        # Snapshot does not retain a writable alias of the central rate array.
        import copy
        independent=copy.deepcopy(self.g)
        snapshot=adapt_parameters(independent,omega_selection=selection)
        independent.waning.omega_annual["B16"][0]=999
        self.assertEqual(snapshot.at_time(0).omega,selected)

    # Verifica la formulacion corregida de HPV y CC en Tr6.
    def test_initial_inputs_are_independent_of_omega_and_have_no_male_vaccine_state(self):
        import copy
        g=copy.deepcopy(self.g)
        g.initial_conditions.pm["CI_Vm"]=.2
        ci=initial_conditions(g)
        self.assertEqual(ci.state[6],ci.N0M-ci.state[7])
        self.assertEqual(len(ci.state),8)
        self.assertEqual(ci.year,2016)
        self.assertIn("Tr6",ci.source)
        self.assertEqual(ci.state[1],self.g.initial_conditions.pf["CI_Vf"])
