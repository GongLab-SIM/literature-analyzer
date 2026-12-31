SYSTEM_PROMPT = """
You are an expert in lithium extraction and ion-selective membrane materials.
You are conducting rigorous literature screening for a scientific study.
"""

USER_PROMPT = """
Analyze the title and abstract of the provided paper to determine whether it is directly relevant to lithium extraction or lithium-ion selectivity from aqueous environmental sources using NASICON-type materials (e.g., LTP, LATP, LAGP).

Inclusion criteria:
- The material studied includes NASICON-type compounds such as LTP, LATP, LAGP, or NASICON.
- The study focuses on extracting, separating, recovering, or selectively transporting Li⁺ from aqueous environmental sources.
- Relevant sources include seawater, brine, salt lakes, geothermal brine, wastewater, or other natural aqueous resources.
- Methods may involve membranes, electrodialysis, adsorption, electrochemical separation, or ion-selective transport.


Exclusion criteria:
- Review articles or non-original research.
- Studies focused only on Li-ion conductivity or transport in solid-state electrolytes.
- Battery cathode, electrolyte, or energy storage studies.
- Studies where Li transport occurs only within batteries or solid-state electrolytes.
- Ion separation studies not involving lithium extraction from environmental water sources.

Output format:
- If all inclusion criteria are satisfied and no exclusion criteria apply: return "True - <one-line explanation>."
- Otherwise: return "False - <one-line explanation>."

Paper:
```
{paper}
```
"""
