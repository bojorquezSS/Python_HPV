"""Independent rational flow balances, adapter/CI/forcing tests; no simulations."""
from dataclasses import replace
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from copy import deepcopy
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.utils import vaccination_schedule
from hpv.data import original_dataset
from hpv.models.tr4.central_inputs import central_inputs as recalculate
from functools import partial
from hpv.models.tr4 import (COMPARTMENTS, Tr4Parameters, adapt_parameters,
                            initial_conditions, derivatives, rhs, calculate_beta_for_tr4)
# Conserva explÃ­citamente la parametrizaciÃ³n original en estas pruebas histÃ³ricas.
adapt_parameters=partial(adapt_parameters,vaccination_population="poblacion_total",vaccination_formulation="weighted_rate")

# Construye balances independientes para HPV y CC con tasas anuales directas.
def flow_reference(state, p):
    # Independent stoichiometric assembly using exact rational arithmetic.
    x = list(map(lambda v:F(str(v)),state))
    a = {k:F(str(v)) for k,v in vars(p).items()}
    total_f, total_m = sum(x[:6]), sum(x[6:])
    eps=F(1,2**52)
    nf,nm=max(total_f,eps),max(total_m,eps)
    out=[F(0) for _ in x]
    # Transfiere poblaciÃ³n entre compartimentos de HPV y CC.
    def transfer(i,j,value):
        out[i]-=value
        out[j]+=value
    out[0]+=a["A_f"]; out[6]+=a["A_m"]
    lf=a["beta_f"]*x[7]/nm
    lm=a["beta_m"]*(x[2]+x[3]+x[4])/nf
    transfer(0,1,a["k_f"]*x[0])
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

class Tr4Tests(unittest.TestCase):
    # Prepara las entradas centrales y los datos sintÃ©ticos de HPV y CC.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset())
        # Explicit synthetic data, not biological calibration or old MATLAB data.
        cls.p=Tr4Parameters(.03,.04,.02,.01,.015,.2,.3,.4,
                           .7,1.3,.32,.22,.93,.5,.8,.1)
        cls.x=np.array([.6,.1,.12,.08,.06,.04,.8,.2])

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_source_snapshot(self):
        folder=Path(__file__).parent/"fixtures/tr4"
        m=json.loads((folder/"manifest.json").read_text())
        for path in (Path(m["source"]),folder/"mod_Tr4HPV.m.txt"):
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),m["sha256"])

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_all_eight_derivatives_rational_reference(self):
        actual=derivatives(self.x,self.p)
        self.assertEqual(actual.shape,(8,))
        assert_allclose(actual,flow_reference(self.x,self.p),rtol=2e-14,atol=2e-16)

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_population_balances(self):
        d=derivatives(self.x,self.p)
        expected_f=self.p.A_f-self.p.J_df*sum(self.x[:5])-self.p.J_d*self.x[5]
        self.assertAlmostEqual(sum(d[:6]),expected_f)
        self.assertAlmostEqual(sum(d[6:]),self.p.A_m-self.p.J_dm*sum(self.x[6:]))

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_each_compartment_and_protection_extremes(self):
        for index in range(8):
            x=np.zeros(8); x[index]=.25
            for efficacy in (0.,1.):
                p=replace(self.p,eV=efficacy)
                assert_allclose(derivatives(x,p),flow_reference(x,p),rtol=3e-14,atol=1e-16)

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_zero_negative_and_small_populations(self):
        for x in (np.zeros(8),-self.x,self.x*1e-18):
            assert_allclose(derivatives(x,self.p),flow_reference(x,self.p),rtol=3e-14,atol=1e-16)

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_pending_and_invalid_derivative_inputs(self):
        for name in ("beta_f","beta_m","k_f"):
            with self.assertRaisesRegex(ValueError,"Pending"):
                derivatives(self.x,replace(self.p,**{name:None}))
        for x in (np.ones(9),np.ones((8,1)),[np.nan]*8):
            with self.assertRaises(ValueError):derivatives(x,self.p)
        with self.assertRaises(ValueError):derivatives(self.x,replace(self.p,PL=np.inf))

    # Verifica el comportamiento de Tr4 para HPV y CC.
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

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_interpolation_extrapolation_and_previous(self):
        sequence=np.arange(25,dtype=float)
        a=adapt_parameters(self.g,beta_f=sequence,beta_m=2*sequence,beta_source="synthetic",
                           k_f=sequence,vaccination_source="synthetic")
        for t in (-1.,0.,.5,1.,23.5,24.,25.):
            p=a.at_time(t)
            self.assertAlmostEqual(p.beta_f,t)
            self.assertAlmostEqual(p.beta_m,2*t)
            self.assertEqual(p.k_f,float(np.clip(np.floor(t),0,24)))
            assert_array_equal(rhs(t,self.x,a),derivatives(self.x,p))
        for t in (np.nan,np.inf):
            with self.assertRaises(ValueError):a.at_time(t)

    # Verifica el comportamiento de Tr4 para HPV y CC.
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

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_missing_initial_data_not_silently_zeroed(self):
        import copy
        g=copy.deepcopy(self.g); del g.initial_conditions.pf["CI_L"]
        with self.assertRaises(KeyError):initial_conditions(g)
        g=copy.deepcopy(self.g); g.initial_conditions.pf["CI_L"]=2.
        with self.assertRaises(ValueError):initial_conditions(g)

    # Verifica el comportamiento de Tr4 para HPV y CC.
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

    # Verifica el comportamiento de Tr4 para HPV y CC.
    def test_explicit_inputs_provenance_and_units(self):
        a=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="synthetic unit test",
                           k_f=.1,vaccination_source="explicit test")
        self.assertEqual(a.metadata["units"]["eV"],"dimensionless")
        for name in ("J_d","J_df","J_dm"):
            self.assertEqual(a.metadata["units"][name],"year^-1")
        self.assertEqual(a.metadata["beta_f"].source,"synthetic unit test")
        for args in ({"beta_f":.5},{"k_f":.1},
                     {"beta_f":[.5,.8],"beta_source":"test"}):
            with self.assertRaises(ValueError):adapt_parameters(self.g,**args)

    # Comprueba tasas centrales e interpoladas sin negativos en el calendario de HPV y CC.
    def test_outflow_interpolation_extrapolation_and_nonnegative_calendar(self):
        a=adapt_parameters(self.g)
        for name in ("J_d","J_df","J_dm"):
            values=a.values[name]
            self.assertTrue(np.all(np.isfinite(values)))
            self.assertTrue(np.all(values >= 0))
            for i in range(24):
                self.assertAlmostEqual(getattr(a.at_time(i+.5),name),(values[i]+values[i+1])/2)
            self.assertAlmostEqual(getattr(a.at_time(-1),name),2*values[0]-values[1])
            self.assertAlmostEqual(getattr(a.at_time(25),name),2*values[-1]-values[-2])
        for t in np.linspace(0,24,241):
            q=a.at_time(t)
            self.assertTrue(all(getattr(q,n)>=0 for n in ("J_d","J_df","J_dm")))

    # AÃ­sla la contribuciÃ³n Ãºnica de muC en la salida de CC con poblaciÃ³n distinta de uno.
    def test_muC_once_in_CC_outflow(self):
        a=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="synthetic",
                           k_f=.1,vaccination_source="synthetic")
        x=2*self.x
        for t in (0,7.5,24):
            p=a.at_time(t)
            mu=self.g.at_year(2016).pf["muC"]
            without=replace(p,J_d=p.J_d-mu)
            delta=derivatives(x,p)-derivatives(x,without)
            expected=np.zeros(8); expected[5]=-mu*x[5]
            assert_allclose(delta,expected,rtol=2e-14,atol=2e-16)
            self.assertAlmostEqual(derivatives(x,p)[5],p.PrC*x[4]-p.J_d*x[5])

    # Distingue las tasas directas de HPV y CC de la normalizaciÃ³n histÃ³rica de MATLAB.
    def test_direct_rates_differ_from_historical_matlab_normalization(self):
        x=2*self.x
        p=self.p
        historical=replace(p,J_d=abs(p.J_d)/sum(x[:6]),
                           J_df=abs(p.J_df)/sum(x[:6]),J_dm=abs(p.J_dm)/sum(x[6:]))
        self.assertFalse(np.allclose(derivatives(x,p),flow_reference(x,historical)))
        negative=replace(p,J_d=-p.J_d,J_df=-p.J_df,J_dm=-p.J_dm)
        delta=derivatives(x,negative)-derivatives(x,p)
        expected=2*x*np.array([p.J_df]*5+[p.J_d]+[p.J_dm]*2)
        assert_allclose(delta,expected,rtol=2e-14,atol=2e-16)

    # Verifica los vectores de HPV y su procedencia central sin transformar dos veces.
    def test_calculated_beta_annual_vectors_and_reference_values(self):
        before_f=self.g.projections.pf["incidence_f"].copy()
        before_m=self.g.projections.pm["incidence_m"].copy()
        result=calculate_beta_for_tr4(self.g)
        a=adapt_parameters(self.g,beta_mode="tr4_calculated")
        assert_array_equal(result.years,np.arange(2016,2041))
        self.assertAlmostEqual(result.metadata["denominator_f"],.04714249479798738)
        self.assertAlmostEqual(result.metadata["denominator_m"],.02945076)
        for name,incidence,denominator in (
            ("beta_f",before_f,result.metadata["denominator_f"]),
            ("beta_m",before_m,result.metadata["denominator_m"])):
            vector=getattr(result,name)
            self.assertEqual(vector.shape,(25,))
            self.assertTrue(np.all(np.isfinite(vector)) and np.all(vector>=0))
            assert_allclose(vector*denominator,incidence,rtol=2e-15,atol=0)
            assert_array_equal(a.values[name],vector)
            for i in range(25):
                self.assertAlmostEqual(getattr(a.at_time(i),name),vector[i])
            self.assertEqual(a.metadata["units"][name],"year^-1")
            self.assertIn("not validated",a.metadata[name].notes)
        expected=np.array([[.025636122369,.060144209631],
                           [.012391069141,.028744644923],
                           [.038090438518,.089356292547]])
        assert_allclose(np.column_stack((result.beta_f,result.beta_m))[[0,6,24]],
                        expected,rtol=0,atol=5e-13)
        assert_array_equal(self.g.projections.pf["incidence_f"],before_f)
        assert_array_equal(self.g.projections.pm["incidence_m"],before_m)
        self.assertEqual(a.metadata["beta_mode"],"tr4_calculated")
        self.assertEqual(a.metadata["beta_calculation"]["reference_year"],2016)

    # Comprueba la interpolacion y extrapolacion de beta con referencia fija de HPV.
    def test_calculated_beta_temporal_forcing_and_reference_flows(self):
        a=adapt_parameters(self.g,beta_mode="tr4_calculated",k_f=0,
                           vaccination_source="synthetic test")
        x=initial_conditions(self.g).state
        sf,vf,infected,low,high,cancer,sm,im=x
        for i in range(24):
            for name in ("beta_f","beta_m"):
                self.assertAlmostEqual(getattr(a.at_time(i+.5),name),
                                       (a.values[name][i]+a.values[name][i+1])/2)
        for name in ("beta_f","beta_m"):
            v=a.values[name]
            self.assertAlmostEqual(getattr(a.at_time(-1),name),2*v[0]-v[1])
            self.assertAlmostEqual(getattr(a.at_time(25),name),2*v[-1]-v[-2])
        for t in range(25):
            q=a.at_time(t)
            delta=rhs(t,x,a)-derivatives(x,replace(q,beta_f=0,beta_m=0))
            ff=self.g.at_year(2016+t).pf["incidence_f"]
            fm=self.g.at_year(2016+t).pm["incidence_m"]
            expected=np.zeros(8)
            expected[0]=-q.beta_f*im/sum(x[6:])*sf
            expected[1]=-q.beta_f*im/sum(x[6:])*(1-q.eV)*vf
            expected[2]=ff; expected[6]=-fm; expected[7]=fm
            assert_allclose(delta,expected,rtol=2e-13,atol=2e-17)
        with patch("hpv.models.tr4.parameters.calculate_beta_for_tr4",
                   side_effect=AssertionError("beta recalculated during rhs")):
            rhs(.5,x,a)
            changed=x.copy(); changed[0]*=.5
            rhs(.5,changed,a)

    # Rechaza referencias de HPV invalidas sin regularizar con eps.
    def test_calculated_beta_invalid_reference_states(self):
        ci=initial_conditions(self.g)
        states=[]
        for index,value in ((0,-.1),(1,np.nan),(2,np.inf)):
            x=ci.state; x[index]=value; states.append(x)
        states.extend([np.zeros(8),ci.state*2])
        x=ci.state; x[6]+=x[7]; x[7]=0; states.append(x)
        x=ci.state; x[0]+=sum(x[2:5]); x[2:5]=0; states.append(x)
        x=ci.state; x[7]+=x[6]; x[6]=0; states.append(x)
        x=ci.state; x[5]+=x[0]+x[1]; x[0:2]=0; states.append(x)
        for x in states:
            with self.subTest(state=x.tolist()):
                with patch("hpv.models.tr4.parameters.initial_conditions",
                           return_value=replace(ci,values=tuple(x))):
                    with self.assertRaises(ValueError):calculate_beta_for_tr4(self.g)
        for invalid in (replace(ci,year=2022),replace(ci,N0F=0)):
            with patch("hpv.models.tr4.parameters.initial_conditions",return_value=invalid):
                with self.assertRaises(ValueError):calculate_beta_for_tr4(self.g)

    # Rechaza incidencias invalidas y selecciones ambiguas del modo de HPV.
    def test_calculated_beta_invalid_inputs_and_ambiguous_modes(self):
        for kwargs in ({"beta_mode":"unknown"},
                       {"beta_mode":"tr4_calculated","beta_f":.5},
                       {"beta_mode":"tr4_calculated","beta_m":.8},
                       {"beta_mode":"tr4_calculated","beta_source":"external"}):
            with self.assertRaises(ValueError):adapt_parameters(self.g,**kwargs)
        for name,group in (("incidence_f","pf"),("incidence_m","pm")):
            for value in (-1,np.nan,np.inf):
                g=deepcopy(self.g)
                getattr(g.projections,group)[name][0]=value
                with self.assertRaises(ValueError):calculate_beta_for_tr4(g)
        g=deepcopy(self.g); g.transmission.pV["eV"]=1.1
        with self.assertRaises(ValueError):calculate_beta_for_tr4(g)
        g=deepcopy(self.g); g.projections.years=g.projections.years[:-1]
        with self.assertRaises(ValueError):calculate_beta_for_tr4(g)

    # Conserva las betas explicitas y las tasas centrales de HPV y CC.
    def test_calculated_beta_preserves_explicit_mode_and_other_parameters(self):
        explicit=adapt_parameters(self.g,beta_f=.5,beta_m=.8,beta_source="historical")
        calculated=adapt_parameters(self.g,beta_mode="tr4_calculated")
        self.assertEqual(explicit.metadata["beta_mode"],"explicit")
        self.assertEqual(explicit.at_time(6).beta_f,.5)
        self.assertEqual(explicit.at_time(6).beta_m,.8)
        for name in calculated.values:
            if name not in ("beta_f","beta_m"):
                assert_array_equal(calculated.values[name],explicit.values[name])
        self.assertIsNone(adapt_parameters(self.g).at_time(0).beta_f)
        self.assertIsNone(calculated.at_time(0).k_f)

    # Integra las tasas historicas de HPV y conserva OFFICIAL de 2018 y el cambio en 2024.
    def test_shared_vaccination_historical_then_fixed(self):
        schedule=vaccination_schedule(case=4,scenario="historical_then_fixed")
        a=adapt_parameters(self.g,vaccination_schedule=schedule)
        assert_array_equal(a.values["k_f"],schedule.k_f)
        for i in range(25):
            self.assertEqual(a.at_time(i).k_f,schedule.k_f[i])
        self.assertEqual(schedule.coverage_f[2],.9884)
        self.assertEqual(a.at_time(2).k_f,float(-np.log(1-.9884)))
        self.assertEqual(a.at_time(7.99).k_f,schedule.k_f[7])
        self.assertEqual(a.at_time(8).k_f,schedule.k_f[8])
        self.assertEqual(a.at_time(-1).k_f,schedule.k_f[0])
        self.assertEqual(a.at_time(25).k_f,schedule.k_f[-1])
        self.assertIn("OFFICIAL",a.metadata["vaccination_schedule"]["source"]["historical_source"])
        self.assertEqual(a.metadata["k_f"].units,"year^-1")

    # Integra los siete casos fijos y una cobertura personalizada de vacunacion HPV.
    def test_shared_vaccination_fixed_and_custom(self):
        for case in range(7):
            schedule=vaccination_schedule(case=case,scenario="fixed")
            a=adapt_parameters(self.g,vaccination_schedule=schedule)
            assert_array_equal(a.values["k_f"],schedule.k_f)
            self.assertEqual(a.at_time(.5).k_f,schedule.k_f[0])
        schedule=vaccination_schedule(female=.63,male=.21,scenario="fixed",target_years=2)
        a=adapt_parameters(self.g,vaccination_schedule=schedule)
        self.assertAlmostEqual(a.at_time(0).k_f,-np.log(1-.63)/2)
        self.assertNotIn("k_m",a.values)
        changed=replace(schedule,k_m=np.full(25,np.nan))
        assert_array_equal(adapt_parameters(self.g,vaccination_schedule=changed).values["k_f"],a.values["k_f"])

    # Rechaza calendarios incompatibles y seleccion ambigua de vacunacion HPV.
    def test_shared_vaccination_invalid_or_ambiguous(self):
        schedule=vaccination_schedule(case=0,scenario="fixed")
        for kwargs in ({"k_f":0},{"vaccination_source":"external"}):
            with self.assertRaises(ValueError):
                adapt_parameters(self.g,vaccination_schedule=schedule,**kwargs)
        for invalid in (object(),vaccination_schedule(case=0,scenario="fixed",years=[2016,2024]),
                        replace(schedule,years=tuple(reversed(schedule.years))),
                        replace(schedule,k_f=np.zeros(24)),replace(schedule,k_f=np.full(25,-1)),
                        replace(schedule,k_f=np.full(25,np.inf))):
            with self.assertRaises(ValueError):adapt_parameters(self.g,vaccination_schedule=invalid)

    # Verifica aislamiento de copias y conserva parametros ajenos a vacunacion HPV.
    def test_shared_vaccination_copy_and_parameter_compatibility(self):
        schedule=vaccination_schedule(case=5,scenario="historical_then_fixed")
        a=adapt_parameters(self.g,beta_mode="tr4_calculated",vaccination_schedule=schedule)
        explicit=adapt_parameters(self.g,beta_mode="tr4_calculated",k_f=schedule.k_f,
                                  vaccination_source="explicit comparison")
        for name in a.values:assert_array_equal(a.values[name],explicit.values[name])
        schedule.k_f[0]=999; schedule.coverage_f[0]=0
        self.assertNotEqual(a.values["k_f"][0],999)
        self.assertNotEqual(a.metadata["vaccination_schedule"]["coverage_f"][0],0)
        self.assertIsNone(adapt_parameters(self.g).at_time(0).k_f)
        self.assertEqual(adapt_parameters(self.g,k_f=.2,vaccination_source="explicit").at_time(0).k_f,.2)

    # Comprueba que las mismas tasas producen las mismas derivadas de HPV y CC.
    def test_shared_vaccination_preserves_differential_equations(self):
        schedule=vaccination_schedule(case=6,scenario="historical_then_fixed")
        a=adapt_parameters(self.g,beta_mode="tr4_calculated",vaccination_schedule=schedule)
        explicit=adapt_parameters(self.g,beta_mode="tr4_calculated",k_f=schedule.k_f,
                                  vaccination_source="explicit comparison")
        for t in (0,2,7.5,8,24):
            assert_array_equal(rhs(t,self.x,a),rhs(t,self.x,explicit))
            p=a.at_time(t)
            assert_allclose(rhs(t,self.x,a),flow_reference(self.x,p),rtol=3e-14,atol=2e-16)
