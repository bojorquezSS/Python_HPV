"""Referencia histórica constante; nunca extrapola los adaptadores temporales."""
from dataclasses import replace
from hpv.models.tr4.parameters import Tr4Parameters

# Extrae las tasas centrales de 2016 sin utilizar las betas calculadas desde CI.
def reference_parameters(dataset):
    y = dataset.at_year(2016)
    return Tr4Parameters(A_f=y.pf["Af"], A_m=y.pm["Am"], J_d=y.pf["d"],
        J_df=y.pf["df"], J_dm=y.pm["dm"], PL=y.pf["PL"], PH=y.pf["PH"],
        PrC=y.pf["PrC"], gamma_f=y.pf["gammaf"], gamma_m=y.pm["gammam"],
        r_I=y.pf["rL"], r_L=y.pf["rH"], eV=y.pV["eV"], beta_f=1., beta_m=1., k_f=0.)

# Sustituye únicamente los coeficientes candidatos de transmisión.
def with_betas(reference, betas):
    return replace(reference, beta_f=float(betas[0]), beta_m=float(betas[1]))
