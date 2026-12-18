"""Deterministic classroom tasks for Physics, Chemistry and Biology."""
from fractions import Fraction

from topics.tasks import Task


def positive(*values):
    return all(value > 0 for value in values)


def _force_values(right, left, *_):
    return right >= 0 and left >= 0


def _ion(atomic_number, charge):
    return 1 <= atomic_number <= 118 and -3 <= charge <= 3 and atomic_number - charge > 0


def _genotypes(parent_a, parent_b):
    labels = ("aa", "Aa", "AA")
    return labels[parent_a], labels[parent_b]


def _parents(*parents):
    return all(0 <= parent <= 2 for parent in parents)


def _offspring(parent_a, parent_b, dominant_copies):
    """Count equal-probability gamete pairings for a single Mendelian locus."""
    gametes_a = (1,) * parent_a + (0,) * (2-parent_a)
    gametes_b = (1,) * parent_b + (0,) * (2-parent_b)
    return Fraction(sum(a+b == dominant_copies for a in gametes_a for b in gametes_b), 4)


def _probability_inputs(energy, *percentages):
    return energy > 0 and all(0 <= value <= 100 for value in percentages)


SCIENCE_TASKS = {
    "signed_force": Task(2, "Forces of {0} N right and {1} N left act on a trolley. With right positive, give the net force in N.",
                         lambda right,left: right-left,
                         "Choose the positive direction first. Subtract the leftward {1} N from the rightward {0} N.",
                         valid=_force_values),
    "net_force_from_mass": Task(2, "An object of mass {0} kg accelerates at {1} m/s². Find the magnitude of its net force in N.",
                                 lambda mass,acc: mass*acc, "Newton’s second law gives |F| = {0} × {1}.",
                                 valid=lambda mass,acc: mass>0 and acc>=0),
    "acceleration_from_forces": Task(3, "A {2} kg trolley has {0} N right and {1} N left. With right positive, give acceleration in m/s².",
                                     lambda right,left,mass: Fraction(right-left,mass),
                                     "Find the signed net force {0} − {1}, then divide by the mass {2}.",
                                     valid=lambda right,left,mass: _force_values(right,left) and mass>0),
    "wave_speed": Task(2, "A wave has frequency {0} Hz and wavelength {1} m. Find its speed in m/s.",
                        lambda f,wavelength: f*wavelength, "Use v = fλ. Multiply {0} by {1}.", valid=positive),
    "wave_period": Task(1, "A repeating wave has frequency {0} Hz. Find its period in s.",
                         lambda f: Fraction(1,f), "One cycle lasts 1/f second. Evaluate 1/{0}.", valid=positive),
    "wave_wavelength": Task(2, "A wave travels at {0} m/s with frequency {1} Hz. Find its wavelength in m.",
                             lambda speed,f: Fraction(speed,f), "Use λ = v/f. Divide {0} by {1}.", valid=positive),
    "dc_current": Task(2, "An ideal {0} V source is across a {1} Ω resistor. Find the current in A.",
                        lambda v,r: Fraction(v,r), "Use I = V/R. Divide {0} by {1}.", valid=positive),
    "series_resistance": Task(2, "Resistors of {0} Ω and {1} Ω are connected in series. Find the equivalent resistance in Ω.",
                               lambda first,second: first+second, "The same current passes through both. Add {0} and {1}.", valid=positive),
    "parallel_resistance": Task(2, "Resistors of {0} Ω and {1} Ω are connected in parallel. Find the equivalent resistance in Ω.",
                                 lambda first,second: Fraction(first*second,first+second),
                                 "Add reciprocals, 1/{0} + 1/{1}, then take the reciprocal of the sum.", valid=positive),
    "neutrons": Task(2, "An isotope has mass number {0} and atomic number {1}. How many neutrons are in its nucleus?",
                     lambda mass,atomic: mass-atomic, "The mass number counts protons and neutrons. Subtract {1} from {0}.",
                     valid=lambda mass,atomic: 1<=atomic<=118 and mass>=atomic),
    "ion_electrons": Task(2, "An ion has atomic number {0} and signed charge {1} in elementary-charge units. How many electrons does it have?",
                          lambda z,q: z-q, "Atomic number gives the proton count. Electron count is {0} − ({1}).",
                          valid=_ion),
    "isotope_mean_mass": Task(3, "Isotopes of masses {0} u and {1} u are present. The first is {2}% abundant. Find the mean mass in u.",
                              lambda a,b,p: Fraction(a*p+b*(100-p),100),
                              "Weight {0} by {2}/100 and {1} by the remaining fraction. Add the two terms.",
                              valid=lambda a,b,p: 0<a<b and 0<p<100),
    "moles_from_mass": Task(2, "A sample has mass {0} g and molar mass {1} g/mol. Calculate its amount in mol.",
                            lambda mass,molar_mass: Fraction(mass,molar_mass), "Use n = m/M. Divide {0} g by {1} g/mol.", valid=positive),
    "mass_from_moles": Task(2, "A sample contains {0} mol of a substance with molar mass {1} g/mol. Find its mass in g.",
                             lambda n,m: n*m, "Use m = nM. Multiply {0} mol by {1} g/mol.", valid=positive),
    "bicarbonate_ratio": Task(1, "Given 2 NaHCO₃ → Na₂CO₃ + CO₂ + H₂O, how many mol CO₂ come from {0} mol NaHCO₃?",
                               lambda n: Fraction(n,2), "The coefficients give 1 mol CO₂ for every 2 mol NaHCO₃.", valid=positive),
    "molar_concentration": Task(2, "A solution has {0} mmol solute in {1} mL. Give its amount concentration in mol/dm³.",
                                lambda n,v: Fraction(n,v), "Convert both numerical quantities by dividing by 1000. Their ratio stays {0}/{1}.", valid=positive),
    "solute_millimoles": Task(2, "A solution at {0} mol/dm³ has volume {1} mL. Find the amount of solute in mmol.",
                               lambda c,v: c*v, "Numerically, mol/dm³ equals mmol/mL. Multiply {0} by {1}.", valid=positive),
    "diluted_concentration": Task(3, "In a model, {1} mL at {0} mol/dm³ is diluted to {2} mL. Give the final concentration in mol/dm³.",
                                  lambda c,start,end: Fraction(c*start,end),
                                  "Solute amount stays constant. Use the ratio of volumes to find {0} × {1}/{2}.",
                                  valid=lambda c,start,end: c>0 and 0<start<end),
    "pea_heterozygous": Task(2, "Pea plants {0} and {1} are crossed for one trait. Give the probability of an Aa offspring as a fraction.",
                             lambda first,second: _offspring(first,second,1),
                             "Each parent contributes one equally likely allele. Count the Aa boxes and divide by four.",
                             valid=_parents, display=_genotypes),
    "pea_dominant": Task(2, "Cross pea plants {0} and {1}. A is fully dominant. Give the probability of the dominant phenotype as a fraction.",
                          lambda first,second: 1-_offspring(first,second,0),
                          "AA and Aa both have the dominant phenotype. Count their boxes out of four.",
                          valid=_parents, display=_genotypes),
    "pea_recessive": Task(2, "Cross pea plants {0} and {1}. A is fully dominant. Give the probability of the recessive phenotype as a fraction.",
                           lambda first,second: _offspring(first,second,0),
                           "Only aa gives the recessive phenotype. Count the aa boxes out of four.",
                           valid=_parents, display=_genotypes),
    "oxygen_proxy_rate": Task(2, "In a teaching dataset, net O₂ output is {0} mL in {1} min. Give the mean net rate in mL/min.",
                              lambda amount,time: Fraction(amount,time),
                              "Divide net oxygen output by the time interval. This net rate is a proxy for photosynthetic activity.",
                              valid=lambda amount,time: amount>=0 and time>0),
    "oxygen_rate_change": Task(2, "Net O₂ rates at two light levels are {0} and {1} mL/min. Give second minus first in mL/min.",
                                lambda first,second: second-first, "Subtract the first reading from the second. A zero change can suggest a plateau.",
                                valid=lambda *rates: min(rates)>=0),
    "oxygen_rate_ratio": Task(2, "Two light settings give net O₂ rates {0} and {1} mL/min. How many times the first rate is the second?",
                               lambda first,second: Fraction(second,first),
                               "Divide the second reading by the first. A ratio of 1 means no change in this dataset.",
                               valid=lambda first,second: first>0 and second>=0),
    "energy_transfer": Task(2, "A trophic level contains {0} kJ. In a model, {1}% reaches the next level. How many kJ reach it?",
                            lambda energy,pct: Fraction(energy*pct,100), "Multiply the starting energy by {1}/100.",
                            valid=_probability_inputs),
    "transfer_efficiency": Task(2, "A trophic level has {0} kJ. The next receives {1} kJ. Give the transfer efficiency as a percentage number.",
                                 lambda start,end: Fraction(100*end,start),
                                 "Divide energy received by energy available, then multiply by 100.",
                                 valid=lambda start,end: start>0 and 0<=end<=start),
    "energy_two_levels": Task(3, "Starting at {0} kJ, two transfers have efficiencies {1}% and {2}%. Give the final energy in kJ.",
                              lambda energy,first,second: Fraction(energy*first*second,10_000),
                              "Apply {1}/100 to the first level and {2}/100 to that result. Energy not transferred still goes elsewhere.",
                              valid=_probability_inputs),
}
