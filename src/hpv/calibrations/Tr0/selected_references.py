"""Selected F1/G constraints only; no calibrated parameters or regularization centers."""
from dataclasses import replace
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.special import expit, logit
from .Tr0_eA import experiment as ea

ROOT = Path(__file__).resolve().parents[4]
IDS = {"F1": "Tr0_eB", "G": "Tr0_eC"}
SCIENTIFIC_CONFIGURATION = ROOT/"src/hpv/calibrations/tr4/selected/scientific_configuration.json"


def selected_reference(candidate):
    """Legacy name: read only policies/conditioning, never selected calibrated values."""
    if candidate not in IDS:
        raise ValueError("Candidate must be F1 or G.")
    config = json.loads(SCIENTIFIC_CONFIGURATION.read_text(encoding="utf-8"))
    policy = config["candidates"][candidate]["initial_condition_policy"]
    conditioning = config["inputs"]["conditioning"]
    if policy["initial_vaccination"] != "Vf0 exactly zero":
        raise ValueError("Review selected initial vaccination policy.")
    box = policy.get("conditional_domains")
    domain = None if box is None else np.sum([box[n] for n in ("If0", "L0", "H0")], axis=0)
    return dict(candidate=candidate, experiment=IDS[candidate],
        source=str(SCIENTIFIC_CONFIGURATION.relative_to(ROOT)),
        source_sha256=hashlib.sha256(SCIENTIFIC_CONFIGURATION.read_bytes()).hexdigest(),
        original_initial_policy=policy, original_conditioning=conditioning,
        aggregate_domain=domain,
        aggregation="Projection of nonnegative Tr4 If0+L0+H0 onto Tr0 If0; sum of G box endpoints, no selected-state transfer.",
        transferred_restrictions=dict(
            common="Vf0=Vm0=Rf0=Rm0=0; If0+Cf0<0.5; Im0<0.5; nonnegative states; susceptible states by balance",
            If0="F1: nonnegative aggregate and population balance, already implied by Tr0 majority" if domain is None else
                "G: aggregate conditional domain [0.0269767,0.0360892], not joint 95% confidence interval",
            incompatible_fixed_coordinates="Tr4 fixed Im0/Cf0 are NOT transferred: all six Tr0 coordinates remain free",
            rates="Only nonnegative rates are compatible; no Tr4 rates or temporal multipliers transferred"),
        initialization="Common Tr0 central starting point only; G If0 starts at aggregate interval midpoint, not at selected calibrated state",
        selected_parameters_used=False, selected_initial_state_used=False, regularization_centers_used=False)


class ReferenceExperiment(ea.Experiment):
    def __init__(self, candidate, config=ea.Config()):
        self.transfer = selected_reference(candidate)
        super().__init__(config)
        self.experiment_id = IDS[candidate]
        self.aggregate_domain = self.transfer["aggregate_domain"]
        if self.aggregate_domain is not None:
            self.reference[0] = float(np.mean(self.aggregate_domain))
            self.initial = replace(self.initial, I0F=self.reference[0], S0F=1-self.reference[0]-self.reference[2])
        self.z_reference = self.encode(self.reference)
        self.model(self.reference)

    def encode(self, theta):
        if self.aggregate_domain is None:
            return super().encode(theta)
        theta = np.asarray(theta, float)
        super().encode(theta)
        lo, hi = self.aggregate_domain
        if not lo < theta[0] < hi:
            raise ValueError("G starting point must be interior to aggregate domain.")
        return np.r_[logit((theta[0]-lo)/(hi-lo)), logit(theta[1]/.5),
                     logit(theta[2]/(.5-theta[0])), logit(theta[3:]/self.rate_ceilings)]

    def decode(self, z):
        if self.aggregate_domain is None:
            return super().decode(z)
        guard = 8*np.finfo(float).eps
        unit = np.clip(expit(z), guard, 1-guard)
        lo, hi = self.aggregate_domain
        i = lo+(hi-lo)*unit[0]
        return np.r_[i, .5*unit[1], (.5-i)*unit[2], self.rate_ceilings*unit[3:]]

    def model(self, theta):
        if self.aggregate_domain is not None:
            lo, hi = self.aggregate_domain
            if not lo <= theta[0] <= hi:
                raise ValueError("If0 fuera del dominio agregado condicional de G.")
        initial, parameters = super().model(theta)
        metadata = {n: replace(v, source=v.source.replace("Tr0_eA", self.experiment_id))
                    for n, v in parameters.metadata.items()}
        return initial, replace(parameters, metadata=metadata)


def execute(candidate, config=ea.Config(), output_root=None, progress=print, *, flat_results=False):
    from .independent_fit import execute as shared_execute
    e = ReferenceExperiment(candidate, config)
    return shared_execute(e, output_root or ROOT/f"results/Tr0/calibracion/{e.experiment_id}", progress,
                          flat_results=flat_results)


def temporal_metrics(rows):
    from .independent_fit import temporal_metrics as shared_metrics
    return shared_metrics(rows)


def compare_runs(a_run, b_run, c_run, output):
    from .independent_fit import compare_runs as shared_compare
    return shared_compare(a_run, b_run, c_run, output)


def main(candidate, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--max-nfev", type=int, default=150)
    parser.add_argument("--vaccination-formulation", choices=ea.VACCINATION_FORMULATIONS, default="weighted_coverage")
    parser.add_argument("--temporal-blocks", action="store_true", help="Ajustar todas las incidencias anuales mediante cuatro bloques.")
    args = parser.parse_args(argv)
    if args.temporal_blocks:
        from .temporal_blocks import execute as execute_blocks
        return execute_blocks(IDS[candidate], ea.Config(max_nfev=args.max_nfev, regularizations=(0.,),
            vaccination_formulation=args.vaccination_formulation), args.output_root)
    return execute(candidate, ea.Config(max_nfev=args.max_nfev, regularizations=(0.,), selected_regularization=0.,
                   vaccination_formulation=args.vaccination_formulation), args.output_root, flat_results=True)
