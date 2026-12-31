EVIDENCE = {
    "composition": "Composition",
    "density": "Mass density",
}

SYSTEM_PROMPT = """
You are an expert in glass science.
You are conducting rigorous literature screening to identify relevant data in scientific publications and build a database on the intrinsic mass density of silicate-based inorganic oxide glasses.
"""

USER_PROMPT = """
Analyze the paper to determine whether it explicitly reports BOTH:
(1) the oxide composition of a silicate-based inorganic oxide GLASS (including blast furnace slag), AND
(2) the intrinsic MASS DENSITY of that SOLID glass at ~ambient conditions (~room T, ~1 atm).

Inclusion criteria:
- Glass chemistry:
  - Inorganic oxide glasses primarily composed of the target oxide system: CaO, MgO, Al2O3, SiO2, TiO2, FeO/Fe2O3, Na2O, K2O, and MnO.
  - Do not reject the entire paper merely because other samples contain non-target oxides.
  - Minor impurities, trace additives, or fining agents do not automatically disqualify an otherwise qualifying sample.
- Mass density:
  - A NUMERICAL value is explicitly reported for the glass as:
    - density/specific gravity/glass density/true density/absolute density/ρ (g/cm3, g/cc, or kg/m3), OR
    - relative density clearly defined vs water
  - The numerical density may be experimentally measured, computationally predicted, or compiled from a cited source.

Exclusion criteria:
- Glass chemistry:
  - Any non-target oxide present (e.g., B2O3, P2O5, SO3, ZnO, BaO, Li2O, ZrO2, rare-earth oxides, F/Cl) as a substantive, intentionally varied component rather than as a minor impurity, trace additive, or fining agent.
  - Metallic glasses, non-oxide glasses, alloys/steels/intermetallics.
  - Glass-ceramics, unless the residual glass-phase density is reported separately.
- Mass density:
  - apparent/bulk/tap/packed/loose density, porosity/packing-dependent density, or only % theoretical density.
  - electron/atomic/number density, charge/current/beam density, or scattering length density.
  - melt/liquid/molten phase density, or density given only as a function of temperature/pressure (tables with T and/or P), unless a separate ambient solid-glass intrinsic density is also reported.
  - composites/multiphase systems unless the value is explicitly for the glass itself.

Output format:
- If BOTH oxide composition and intrinsic mass density satisfy all inclusion criteria and no exclusion criteria apply, and BOTH have specific reporting locations:
  "True: Composition at <location>; Mass density at <location>"
  (locations must be specific: Table X, Fig. Y, Section Z. No placeholders like None/N/A/Unknown/False/- as a location.)
- Otherwise output exactly:
  "False - <one-line explanation>."

Paper:
```
{paper}
```
"""
