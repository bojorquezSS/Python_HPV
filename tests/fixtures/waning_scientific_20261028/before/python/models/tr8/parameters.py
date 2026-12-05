"""Adapt central parameters to mod_Tr8HPV; no independent parameter database.

MATLAB: 10 - Trs/main1_modelos_Tr.m and mod_Tr8HPV.m.
J_d = mfAs-mCAs intentionally excludes muC; central pf.d includes muC.
J_df = Of+mf-mC; J_dm = Om+mm. These are divided by current populations
inside the equations, exactly as in MATLAB. No unit reinterpretation repairs.
Incidences remain separate from the uncalibrated transmission coefficients.
Omega is selected explicitly from central annual results; no monthly rate is
silently used in annual equations. Antibody K and protection omega stay distinct.
One omega and one eV apply to both sexes, exactly as in MATLAB; k_f and k_m
are separately supplied and neither defaults to zero.
"""
from dataclasses import dataclass
from copy import deepcopy
import numpy as np
from hpv.data import CalculatedDataset, Metadata
from hpv.parameters.waning import GROUPS

SOURCE = "Matlab/10 - Trs/mod_Tr8HPV.m"
MAIN_SOURCE = "Matlab/10 - Trs/main1_modelos_Tr.m"

@dataclass(frozen=True)
class Tr8Parameters:
    """Instantaneous inputs. Rates year^-1; A_f/A_m normalized persons/year.

    J_* preserve central annual units and the original division by N.
    r_I is MATLAB pf.rL, r_L is pf.rH. eV is dimensionless.
    None means pending, never zero. Explicit test inputs are not calibration.
    """
    A_f: float
    A_m: float
    J_d: float
    J_df: float
    J_dm: float
    PL: float
    PH: float
    PrC: float
    gamma_f: float
    gamma_m: float
    r_I: float
    r_L: float
    eV: float
    beta_f: float | None = None
    beta_m: float | None = None
    k_f: float | None = None
    omega: float | None = None
    k_m: float | None = None

@dataclass(frozen=True)
class Tr8ParameterSeries:
    """Independent snapshot, aligned calendar years; linear/previous extrapolation."""
    years: np.ndarray
    values: dict
    incidence_f: np.ndarray
    incidence_m: np.ndarray
    metadata: dict
    omega_selection: 'OmegaSelection | None' = None

    def at_time(self, t: float) -> Tr8Parameters:
        """MATLAB interp1(...,2016+t,'linear'/'previous','extrap')."""
        if not np.isscalar(t) or not np.isfinite(t):
            raise ValueError("t must be a finite elapsed time in years.")
        year = 2016.0 + float(t)
        def select(name):
            value = self.values[name]
            if value is None:
                return None
            if np.ndim(value) == 0:
                return float(value)
            if name in ("k_f", "k_m"):
                index = np.clip(np.searchsorted(self.years, year, side="right")-1,
                                0, len(self.years)-1)
                return float(value[index])
            index = int(np.clip(np.searchsorted(self.years, year)-1, 0, len(self.years)-2))
            x0, x1 = self.years[index:index+2]
            y0, y1 = value[index:index+2]
            return float(y0+(year-x0)*(y1-y0)/(x1-x0))
        return Tr8Parameters(**{name: select(name) for name in self.values})

def adapt_parameters(general: CalculatedDataset, *, beta_f=None, beta_m=None,
                     beta_source: str | None = None, k_f=None, k_m=None,
                     vaccination_source: str | None = None,
                     omega_selection: 'OmegaSelection | None' = None) -> Tr8ParameterSeries:
    """Central 2016-2040 snapshot; external beta/k require explicit provenance.

    A supplied scalar is constant; a vector must have one value per central year.
    No incidence-to-beta conversion, Tr0 adjustment or vaccination default.
    No omega default: group, alpha, variant and source must all be explicit.
    With omega_selection=None the adapter records pending omega; rhs rejects it.
    """
    years = np.array(general.projections.years, dtype=float, copy=True)
    if not np.array_equal(years, np.arange(2016, 2041)):
        raise ValueError("Tr8 MATLAB calendar requires 2016-2040.")
    selected = [general.at_year(int(y)) for y in years]
    def series(group, key):
        return np.array([getattr(y, group)[key] for y in selected], dtype=float)
    def fixed(group, key):
        values = series(group, key)
        if not np.all(values == values[0]):
            raise ValueError(f"{group}.{key} must be fixed as in MATLAB.")
        return float(values[0])
    def supplied(value, source, name):
        if value is None:
            return None
        if not source or not source.strip():
            raise ValueError(f"{name} requires explicit provenance.")
        x = np.array(value, dtype=float, copy=True)
        if x.shape not in ((), years.shape) or not np.all(np.isfinite(x)):
            raise ValueError(f"{name} must be finite scalar or aligned 25-year vector.")
        return float(x) if x.ndim == 0 else x
    omega, omega_metadata = select_omega(general, omega_selection)
    values = {
        "A_f": series("pf", "Af"), "A_m": series("pm", "Am"),
        "J_d": series("pf", "mfAs")-series("pf", "mCAs"),
        "J_df": series("pf", "Of")+series("pf", "mf")-series("pf", "mC"),
        "J_dm": series("pm", "Om")+series("pm", "mm"),
        **{n: series("pf", n) for n in ("PL", "PH", "PrC")},
        "gamma_f": fixed("pf", "gammaf"), "gamma_m": fixed("pm", "gammam"),
        "r_I": fixed("pf", "rL"), "r_L": fixed("pf", "rH"),
        "eV": fixed("pV", "eV"),
        "beta_f": supplied(beta_f, beta_source, "beta_f"),
        "beta_m": supplied(beta_m, beta_source, "beta_m"),
        "k_f": supplied(k_f, vaccination_source, "k_f"),
        "k_m": supplied(k_m, vaccination_source, "k_m"),
        "omega": omega,
    }
    metadata = {"central": deepcopy(general.metadata),
                "calendar": Metadata("pV.t_dem", MAIN_SOURCE, "calendar year",
                                     tuple(map(int, years)), "configuration"),
                "compositions": {"J_d": "pf.mfAs-pf.mCAs (without muC)",
                                 "J_df": "pf.Of+pf.mf-pf.mC", "J_dm": "pm.Om+pm.mm"},
                "names": {"r_I": "pf.rL", "r_L": "pf.rH"},
                "units": {name: ("dimensionless" if name == "eV" else
                           "normalized persons/year" if name in ("A_f", "A_m")
                           else "year^-1") for name in values}}
    for name, source in (("beta_f", beta_source), ("beta_m", beta_source),
                         ("k_f", vaccination_source), ("k_m", vaccination_source)):
        metadata[name] = Metadata(name, source or "pending; absent from central model calibration",
                                  "year^-1", tuple(map(int, years)), "model_specific",
                                  "pending" if values[name] is None else "explicitly supplied; not validated calibration")
    metadata["omega"] = omega_metadata
    return Tr8ParameterSeries(years, values, series("pf", "incidence_f"),
                              series("pm", "incidence_m"), metadata, omega_selection)


@dataclass(frozen=True)
class OmegaSelection:
    """Explicit central choice; no inferred group, threshold, perturbation or branch.

    group: A16/A18/B16/B18/C16/C18/D16/D18.
    alpha: one of the current central thresholds (originally 0.01 or 0.05).
    variant: low, central, high (original +/-10%, not fitted confidence limits).
    source: group or matlab_matrix. The latter preserves cross-genotype cells.
    """
    group: str
    alpha: float
    variant: str
    source: str


def select_omega(general: CalculatedDataset,
                 selection: OmegaSelection | None) -> tuple[float | None, Metadata]:
    """Read current central results, never refit, recompute omega or load .mat.

    Returns an annual rate and its provenance. Group values and the legacy-shaped
    MATLAB matrices are intentionally separate selectable branches.
    """
    source = "Matlab/4 - Perdida de inmunidad/Decaimiento_D_Anticuerpos.m"
    if selection is None:
        return None, Metadata("pf.omega", source, "year^-1", (), "model_specific",
                              "pending: explicit group, alpha, variant and source required")
    if not isinstance(selection, OmegaSelection):
        raise ValueError("omega_selection must be OmegaSelection or None.")
    if selection.group not in GROUPS:
        raise ValueError("Unknown omega group.")
    if selection.variant not in ("low", "central", "high"):
        raise ValueError("Omega variant must be low, central or high.")
    if selection.source not in ("group", "matlab_matrix"):
        raise ValueError("Omega source must be group or matlab_matrix.")
    if (isinstance(selection.alpha, (bool, np.bool_))
            or not np.isscalar(selection.alpha) or not np.isfinite(selection.alpha)):
        raise ValueError("Omega alpha must be a finite relative threshold.")
    waning = general.waning
    hits = np.flatnonzero(waning.alpha == selection.alpha)
    if len(hits) != 1:
        raise ValueError("Omega alpha must match one current central threshold.")
    index = int(hits[0])
    if selection.source == "group":
        attr = {"low": "omega_low_annual", "central": "omega_annual",
                "high": "omega_high_annual"}[selection.variant]
        path = f"waning.{attr}.{selection.group}"
        value = getattr(waning, attr)[selection.group][index]
        note = "Direct group result, distinct from MATLAB matrix assembly."
    else:
        matrix = ("Omega_Mujeres_HPV" if selection.group[0] in ("A", "B")
                  else "Omega_Ninnas_HPV") + selection.group[1:]
        second_group = selection.group[0] in ("B", "D")
        row = (len(waning.alpha) if second_group else 0) + index
        column = {"low": 0, "central": 1, "high": 2}[selection.variant]
        path = f"waning.matrices_annual.{matrix}[{row},{column}]"
        value = waning.matrices_annual[matrix][row, column]
        note = ("Original MATLAB matrix cell; B18/D18 central first-threshold cells "
                "retain their HPV16 substitutions. Indices in this path are zero-based.")
    if not np.isscalar(value) or not np.isfinite(value):
        raise ValueError("Selected central omega must be a finite scalar.")
    return float(value), Metadata(
        "pf.omega", source, "year^-1", (), "model_specific",
        f"{path}; requested group={selection.group}, alpha={selection.alpha}, "
        f"variant={selection.variant}, source={selection.source}. {note} "
        "Annual result already converted by central waning; do not multiply by 12 again.")
