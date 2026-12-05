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
from hpv.models.tr8 import (COMPARTMENTS, Tr8Parameters, adapt_parameters,
                            initial_conditions, derivatives, rhs, OmegaSelection, select_omega, MaleInitialPolicy)

# Verifica la formulacion corregida de HPV y CC en Tr8.
def flow_reference(state, p):
    """Independent rational stoichiometric assembly; no production equation calls."""
    x=[F(str(v)) for v in state]
    a={k:F(str(v)) for k,v in vars(p).items()}
    nf=max(sum(x[:6]),F(1,2**52))
    nm=max(sum(x[6:]),F(1,2**52))
    out=[F(0) for _ in x]
    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def transfer(i,j,value):
        out[i]-=value; out[j]+=value
    out[0]+=a["A_f"]; out[6]+=a["A_m"]
    lf=a["beta_f"]*x[8]/nm
    lm=a["beta_m"]*(x[2]+x[3]+x[4])/nf
    for susceptible,vaccinated,infected,force,k,gamma in (
            (0,1,2,lf,a["k_f"],a["gamma_f"]),
            (6,7,8,lm,a["k_m"],a["gamma_m"])):
        transfer(susceptible,vaccinated,k*x[susceptible])
        transfer(vaccinated,susceptible,a["omega"]*x[vaccinated])
        transfer(susceptible,infected,force*x[susceptible])
        transfer(vaccinated,infected,force*(1-a["eV"])*x[vaccinated])
        transfer(infected,susceptible,gamma*x[infected])
    transfer(2,3,a["PL"]*x[2])
    transfer(3,2,a["r_I"]*x[3])
    transfer(3,4,a["PH"]*x[3])
    transfer(4,3,a["r_L"]*x[4])
    transfer(4,5,a["PrC"]*x[4])
    for i in range(5):out[i]-=a["J_df"]*x[i]
    out[5]-=a["J_d"]*x[5]
    for i in (6,7,8):out[i]-=a["J_dm"]*x[i]
    return np.array([float(v) for v in out])

class Tr8Tests(unittest.TestCase):
    # Prepara entradas centrales de HPV y CC.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset())
        # Explicit synthetic data, not biological calibration or old MATLAB data.
        cls.p=Tr8Parameters(.03,.04,.02,.01,.015,.2,.3,.4,
                           .7,1.3,.32,.22,.93,.5,.8,.1,.07,.15)
        cls.x=np.array([.6,.1,.12,.08,.06,.04,.8,.05,.15])

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_source_snapshot(self):
        folder=Path(__file__).parent/"fixtures/tr8"
        m=json.loads((folder/"manifest.json").read_text())
        for name,record in m["matlab"].items():
            for path in (Path(record["path"]),folder/(name+".txt")):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record["sha256"])
        root=Path(__file__).resolve().parents[1]
        for name,digest in m["unchanged_python"].items():
            assert_source_hash(self,root/name,digest)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_all_nine_derivatives_rational_reference(self):
        actual=derivatives(self.x,self.p)
        self.assertEqual(actual.shape,(9,))
        assert_allclose(actual,flow_reference(self.x,self.p),rtol=2e-14,atol=2e-16)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_population_balances(self):
        d=derivatives(self.x,self.p)
        expected_f=self.p.A_f-self.p.J_df*sum(self.x[:5])-self.p.J_d*self.x[5]
        self.assertAlmostEqual(sum(d[:6]),expected_f)
        self.assertAlmostEqual(sum(d[6:]),self.p.A_m-self.p.J_dm*sum(self.x[6:]))

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_each_compartment_and_protection_extremes(self):
        for index in range(9):
            x=np.zeros(9); x[index]=.25
            for efficacy in (0.,1.):
                p=replace(self.p,eV=efficacy)
                assert_allclose(derivatives(x,p),flow_reference(x,p),rtol=3e-14,atol=1e-16)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_zero_negative_populations_and_direct_outflows(self):
        for x in (np.zeros(9),-self.x,self.x*1e-18):
            assert_allclose(derivatives(x,self.p),flow_reference(x,self.p),rtol=3e-14,atol=1e-16)
        negative=replace(self.p,J_d=-.02,J_df=-.01,J_dm=-.015)
        self.assertFalse(np.array_equal(derivatives(self.x,self.p),derivatives(self.x,negative)))

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_pending_and_invalid_derivative_inputs(self):
        for name in ("beta_f","beta_m","k_f","k_m","omega"):
            with self.assertRaisesRegex(ValueError,"Pending"):
                derivatives(self.x,replace(self.p,**{name:None}))
        for x in (np.ones(8),np.ones((9,1)),[np.nan]*9):
            with self.assertRaises(ValueError):derivatives(x,self.p)
        with self.assertRaises(ValueError):derivatives(self.x,replace(self.p,PL=np.inf))

    # Verifica la formulacion corregida de HPV y CC en Tr8.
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
            self.assertIsNone(q.beta_f); self.assertIsNone(q.beta_m); self.assertIsNone(q.k_f); self.assertIsNone(q.k_m)
            self.assertAlmostEqual(q.J_d-(y.pf["mfAs"]-y.pf["mCAs"]),y.pf["muC"])
        self.assertEqual(a.at_time(0).r_I,self.g.progression.pf["rL"])
        self.assertEqual(a.at_time(0).r_L,self.g.progression.pf["rH"])
        assert_array_equal(a.incidence_f,self.g.projections.pf["incidence_f"])
        assert_array_equal(a.incidence_m,self.g.projections.pm["incidence_m"])

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_interpolation_extrapolation_and_previous(self):
        sequence=np.arange(25,dtype=float)
        a=adapt_parameters(self.g,beta_f=sequence,beta_m=2*sequence,beta_source="synthetic",
                           k_f=sequence,k_m=2*sequence,vaccination_source="synthetic",
                           omega_selection=OmegaSelection("A16",.01,"central","group"))
        for t in (-1.,0.,.5,1.,23.5,24.,25.):
            p=a.at_time(t)
            self.assertAlmostEqual(p.beta_f,t)
            self.assertAlmostEqual(p.beta_m,2*t)
            self.assertEqual(p.k_f,float(np.clip(np.floor(t),0,24)))
            self.assertEqual(p.k_m,float(2*np.clip(np.floor(t),0,24)))
            assert_array_equal(rhs(t,self.x,a),derivatives(self.x,p))
        for t in (np.nan,np.inf):
            with self.assertRaises(ValueError):a.at_time(t)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_initial_order_scale_and_central_values(self):
        ci=initial_conditions(self.g)
        self.assertEqual(COMPARTMENTS,("Sf","Vf","If","L","H","Cf","Sm","Vm","Im"))
        self.assertEqual(ci.year,2016)
        self.assertEqual(ci.units,"normalized persons")
        self.assertEqual((ci.N0F,ci.N0M),(1.,1.))
        expected=self.g.initial_conditions.CI.copy()
        assert_allclose(ci.state,expected,rtol=0,atol=2e-16)
        self.assertGreater(ci.state[1],0)
        self.assertAlmostEqual(sum(ci.state[:6]),ci.N0F)
        self.assertAlmostEqual(sum(ci.state[6:]),ci.N0M)
        x=ci.state; x[:]=0
        self.assertGreater(ci.state.sum(),0)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_missing_initial_data_not_silently_zeroed(self):
        import copy
        g=copy.deepcopy(self.g); del g.initial_conditions.pf["CI_L"]
        with self.assertRaises(KeyError):initial_conditions(g)
        g=copy.deepcopy(self.g); g.initial_conditions.pf["CI_L"]=2.
        with self.assertRaises(ValueError):initial_conditions(g)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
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

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_explicit_inputs_provenance_and_units(self):
        a=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="synthetic unit test",
                           k_f=.1,vaccination_source="explicit test")
        self.assertEqual(a.metadata["units"]["eV"],"dimensionless")
        self.assertEqual(a.metadata["units"]["J_d"],"year^-1")
        self.assertEqual(a.metadata["beta_f"].source,"synthetic unit test")
        for args in ({"beta_f":.5},{"k_f":.1},
                     {"beta_f":[.5,.8],"beta_source":"test"}):
            with self.assertRaises(ValueError):adapt_parameters(self.g,**args)


    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_pending_omega_and_explicit_selection(self):
        pending=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="test",
                                 k_f=.1,k_m=.15,vaccination_source="test")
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

    # Verifica la formulacion corregida de HPV y CC en Tr8.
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

    # Verifica la formulacion corregida de HPV y CC en Tr8.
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

    # Verifica la formulacion corregida de HPV y CC en Tr8.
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

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_shared_omega_transfer_in_both_sexes(self):
        base=derivatives(self.x,replace(self.p,omega=0))
        actual=derivatives(self.x,self.p)
        expected=np.zeros(9)
        expected[0]=self.p.omega*self.x[1]; expected[1]=-expected[0]
        expected[6]=self.p.omega*self.x[7]; expected[7]=-expected[6]
        assert_allclose(actual-base,expected,atol=6e-17,rtol=1e-14)
        self.assertAlmostEqual(sum(actual[:6]),sum(base[:6]))
        self.assertAlmostEqual(sum(actual[6:]),sum(base[6:]))
        x=self.x.copy(); x[[1,7]]=0
        assert_array_equal(derivatives(x,self.p),derivatives(x,replace(self.p,omega=0)))

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_reduction_to_tr6_without_male_vaccination(self):
        from hpv.models.tr6 import Tr6Parameters, derivatives as tr6
        args={k:v for k,v in vars(self.p).items() if k!="k_m"}
        x=self.x.copy(); x[7]=0
        expected=tr6(x[[0,1,2,3,4,5,6,8]],Tr6Parameters(**args))
        actual=derivatives(x,replace(self.p,k_m=0))
        assert_array_equal(actual[[0,1,2,3,4,5,6,8]],expected)
        self.assertEqual(actual[7],0)
        root=Path(__file__).resolve().parents[1]
        for path in (root/"src/hpv/models/tr8").glob("*.py"):
            content=path.read_text(encoding="utf-8")
            for model in ("tr0","tr4","tr6"):
                self.assertNotIn("hpv.models."+model,content)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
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

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_original_vs_consistent_male_initialization_is_explicit(self):
        import copy
        g=copy.deepcopy(self.g)
        g.initial_conditions.pm["CI_Vm"]=.2
        original=initial_conditions(g)
        consistent=initial_conditions(g,male_policy="population_consistent")
        self.assertEqual(original.male_policy,MaleInitialPolicy.MATLAB_ORIGINAL)
        self.assertEqual(consistent.male_policy,MaleInitialPolicy.POPULATION_CONSISTENT)
        self.assertEqual(original.state[6],.95)
        self.assertEqual(consistent.state[6],.75)
        self.assertEqual(original.state[7],.2)
        self.assertEqual(consistent.state[7],.2)
        self.assertAlmostEqual(original.male_population,1.2)
        self.assertAlmostEqual(original.male_balance_error,.2)
        self.assertAlmostEqual(consistent.male_population,1.)
        self.assertAlmostEqual(consistent.male_balance_error,0.)
        self.assertEqual(original.consistent_Sm,consistent.state[6])
        self.assertEqual(consistent.original_Sm,original.state[6])
        assert_array_equal(original.state[:6],consistent.state[:6])
        self.assertIn("no renormalization",original.notes)
        self.assertIn("Explicit alternative",consistent.notes)
        self.assertEqual(g.initial_conditions.pm["CI_Vm"],.2)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_original_revised_zero_vm_hides_male_discrepancy(self):
        original=initial_conditions(self.g)
        consistent=initial_conditions(self.g,male_policy="population_consistent")
        self.assertEqual(original.state[7],0)
        self.assertEqual(original.state[8],.05)
        self.assertEqual(original.year,2016)
        self.assertEqual(original.state.shape,(9,))
        assert_array_equal(original.state,consistent.state)
        self.assertAlmostEqual(original.male_balance_error,0)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_initial_policy_year_and_consistent_negative_susceptible_rejected(self):
        import copy
        with self.assertRaises(ValueError):initial_conditions(self.g,male_policy="automatic")
        g=copy.deepcopy(self.g); g.initial_conditions.year=2022
        with self.assertRaisesRegex(ValueError,"2016"):initial_conditions(g)
        g=copy.deepcopy(self.g); g.initial_conditions.pm["CI_Vm"]=1.
        # Preserve the original excess, without clipping; reject a negative residual in opt-in mode.
        self.assertAlmostEqual(initial_conditions(g).male_population,2.)
        with self.assertRaises(ValueError):initial_conditions(g,male_policy="population_consistent")
        g=copy.deepcopy(self.g); del g.initial_conditions.pm["CI_Vm"]
        with self.assertRaises(KeyError):initial_conditions(g)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_independent_male_vaccination_transfer(self):
        base=derivatives(self.x,replace(self.p,k_m=0))
        expected=np.zeros(9); expected[6]=-self.p.k_m*self.x[6]; expected[7]=-expected[6]
        assert_allclose(derivatives(self.x,self.p)-base,expected,atol=6e-17,rtol=1e-14)
        # k_f changes only the female S/V pair.
        expected=np.zeros(9); expected[0]=-self.p.k_f*self.x[0]; expected[1]=-expected[0]
        assert_allclose(derivatives(self.x,self.p)-derivatives(self.x,replace(self.p,k_f=0)),
                        expected,atol=6e-17,rtol=1e-14)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_male_vaccinated_infection_and_denominator(self):
        p=replace(self.p,k_m=0,omega=0,gamma_m=0,J_dm=0)
        lm=p.beta_m*sum(self.x[2:5])/sum(self.x[:6])
        self.assertAlmostEqual(derivatives(self.x,p)[7],-lm*(1-p.eV)*self.x[7])
        self.assertAlmostEqual(derivatives(self.x,p)[8],lm*(self.x[6]+(1-p.eV)*self.x[7]))
        self.assertEqual(derivatives(self.x,replace(p,eV=1))[7],0)
        # Female infection sees Sm+Vm+Im, not just Sm+Im.
        lf=p.beta_f*self.x[8]/sum(self.x[6:])
        expected=lf*(self.x[0]+(1-p.eV)*self.x[1])+p.r_I*self.x[3]-(p.PL+p.gamma_f+abs(p.J_df)/sum(self.x[:6]))*self.x[2]
        self.assertAlmostEqual(derivatives(self.x,p)[2],expected)

    # Verifica la formulacion corregida de HPV y CC en Tr8.
    def test_male_rate_requires_provenance_and_copies_external_array(self):
        with self.assertRaises(ValueError):adapt_parameters(self.g,k_m=.1)
        with self.assertRaises(ValueError):
            adapt_parameters(self.g,k_m=[.1,.2],vaccination_source="synthetic")
        rate=np.arange(25,dtype=float)
        a=adapt_parameters(self.g,k_m=rate,vaccination_source="synthetic")
        rate[:]=999
        self.assertEqual(a.at_time(.5).k_m,0)
        self.assertEqual(a.metadata["k_m"].source,"synthetic")
        self.assertEqual(a.metadata["k_m"].units,"year^-1")
        self.assertIsNone(a.at_time(0).k_f)
