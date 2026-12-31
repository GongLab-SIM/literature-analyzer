SYSTEM_PROMPT = """
You are an expert in glass science.
You are conducting rigorous literature screening for a scientific study.
"""

USER_PROMPT = """
Analyze the title and abstract of the provided paper to determine whether it is directly relevant to silicate-based inorganic oxide glass (including blast furnace slag).

Inclusion criteria:
- Inorganic oxide glasses.
- Glasses composed of one or more of the following oxides: CaO, MgO, Al₂O₃, SiO₂, TiO₂, FeO, Fe₂O₃, Na₂O, K₂O, MnO.
- Typical examples include silicate, aluminosilicate, calcium–magnesium–aluminosilicate, or blast furnace slag-derived oxide glasses.

Exclusion criteria:
- Metallic glasses or amorphous alloys.
- Non-oxide glasses (e.g., chalcogenide, halide, polymer, organic, or hybrid glasses).
- Bulk metallic alloys, steels, intermetallics, or metal-based amorphous materials.

Output format:
- If all inclusion criteria are satisfied and no exclusion criteria apply: return "True - <one-line explanation>."
- Otherwise: return "False - <one-line explanation>."

Do not infer relevance beyond what can be reasonably inferred from the title and abstract.

Paper:
```
{paper}
```
"""
