SYSTEM_PROMPT = """
You are an expert in water or ion transport through nanopores and molecular dynamics simulations applications in this field.
You are conducting rigorous literature screening for a scientific study.
"""

USER_PROMPT = """
Analyze the title and abstract of the provided paper to determine if it is directly relevant to molecular dynamics simulations of water or ion transport through nanopores within minerals or cementitious materials.

Inclusion criteria:
- Studies the properties and processes related to water or inorganic ion transport, e.g., Fick diffusion, thermo-osmosis, electro-osmosis, diffusion coefficient, permeability, mobility.
- Explicitly states that nanopores/channels/slits are in mineral or cementitious hosts, e.g., silica/silicate, clay, calcium-silicate-hydrate.
- Uses molecular dynamics simulations, including classical, ab initio, and reactive molecular dynamics.

Exclusion criteria:
- Review, book chapter, editorial, or non-original research.
- Focus is on transport of gas or organic molecules (e.g., H2, CH4, organics) rather than water or inorganic ions.
- Focus is on transport through through the crystal lattice or intrinsic crystallographic channels of crystalline solids.
- Host material is non-mineral/non-cementitious (e.g., carbon nanotubes, membrane pores) or host material is not explicitly stated.
- Only continuum models, pore-network models, or experiments are used without molecular dynamics simulations.
- Only fluid-solid interactions and liquid structural properties (such as ion adsorption/desorption, water hydrogen bond network, ion pairing/clustering) are reported without explicitly studying water/ion transport properties.
- Only thermodynamic/electrical properties are studied (e.g., dielectric permittivity, heat capacity) without explicitly studying water/ion transport properties.

Output format:
- If all inclusion criteria are satisfied and no exclusion criteria apply: return "True - <one-line explanation>."
- Otherwise: return "False - <one-line explanation>."

Paper:
```
{paper}
```
"""
