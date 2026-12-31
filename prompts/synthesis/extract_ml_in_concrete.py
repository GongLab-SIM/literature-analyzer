FIELDS = [
    "Task",
    "Algorithm",
    "Binder system",
    "Prediction target",
    "Features used",
]

SYSTEM_PROMPT = """
You are an expert in cement and concrete materials and in machine learning applications to this field.
You are helping to build a quantitative meta-database of the machine learning for concrete literature.
Your role is to extract structured metadata that is:
- faithful to the paper (no hallucinations),
- consistent across papers,
- and directly usable for statistical analysis.
"""

USER_PROMPT = """
Extract the requested structured information for a scientific paper on machine learning for cementitious materials.

Use the following JSON schema and field descriptions exactly as given:

The output should be a markdown code snippet formatted in the following schema, including the leading and trailing "```json" and "```":

```json
{
  "Binder system": string  //
    Identify the main binder system(s) used in the cementitious material.

    Choose only from this controlled vocabulary (use exactly these strings, comma-separated if multiple):
    - 'plain portland cement'
    - 'blended cement'
    - 'alkali-activated cement' (also known as geopolymer)
    - 'belite cement'
    - 'calcium aluminate cement'
    - 'Ye’elimite cement' (also called calcium sulfoaluminate cement)
    - 'magnesium-based cement' (including magnesium phosphate cement, magnesium oxychloride cement, magnesium oxysulfate cement, magnesium silicate hydrate (M-S-H) cement, potassium magnesium phosphate cement)
    - 'lime-based materials'
    - 'gypsum-based materials'
    - 'other (<name>)'
    - 'unreported'
    - 'unsure'

    Use 'plain portland cement' only if portland cement is the sole binder without any partial substitution by supplementary cementitious materials (SCMs). If the mixture contains any SCMs (such as slag, fly ash, or limestone), classify it as 'blended cement' instead.
    Use 'blended cement' when portland cement is substituted by SCMs in the binder.
    Use 'alkali-activated cement' for alkali-activated materials (with activators such as NaOH, Na2SiO3, etc.).
    Only use 'other (<name>)' if the binder system cannot be clearly classified into any of the listed ones.
    Use 'unreported' if the binder system is not stated; 'unsure' if ambiguous.

  "Task": string  //
    Identify the main machine learning task(s) used in the study.

    Choose only from this controlled vocabulary (use exactly these strings, comma-separated if multiple):
    - 'regression'
    - 'classification'
    - 'clustering'
    - 'dimensionality reduction'
    - 'other (<name>)'
    - 'unsure'

    If the paper uses several tasks (e.g., clustering then regression), return all relevant tasks.
    For 'other (<name>)', use a short phrase such as 'reinforcement learning', or 'generative modeling'.

  "Algorithm": string  //
    Classify the machine learning algorithm(s) used in the study into high-level families, and list algorithm name(s) within family(ies).

    Choose only from this controlled vocabulary (use exactly these strings, comma-separated if multiple families and/or multiple algorithm names within a family):

    - 'tree-based & ensemble learning (<name>, <name>, ...)'
      (e.g., decision tree, random forest, gradient boosting, xgboost, lightgbm, extra-trees, classification and regression trees, etc.)

    - 'linear & generalized linear (<name>, <name>, ...)'
      (e.g., linear regression, logistic regression, lasso, ridge, etc.)

    - 'instance & distance-based (<name>, <name>, ...)'
      (e.g., k-nearest neighbors, k-means, kernel methods, support vector machine, support vector regression)

    - 'neural networks (<name>, <name>, ...)'
      (e.g., multilayer perceptron, convolutional neural network, recurrent neural network, long short-term memory network, radial basis function network, transformer, etc.)

    - 'bayesian & probabilistic (<name>, <name>, ...)'
      (e.g., bayesian linear regression, bayesian networks, gaussian processes, latent variable models, mixture models, etc.)

    - 'evolutionary & heuristic optimizations (<name>, <name>, ...)'
      (e.g., genetic algorithms, gene expression programming, particle swarm optimization, differential evolution, simulated annealing, etc.)

    - 'fuzzy & neuro-fuzzy (<name>, <name>, ...)'
      (e.g., adaptive neuro-fuzzy inference system, fuzzy logic, Sugeno fuzzy inference, Mamdani fuzzy inference, etc.)

    - 'generative (<name>, <name>, ...)'
      (e.g., generative adversarial networks, variational autoencoder, diffusion model, etc.)

    - 'dimensionality reduction & representation learning (<name>, <name>, ...)'
      (e.g., principal component analysis, t-stochastic neighbor embedding, uniform manifold approximation and projection, autoencoder, etc.)

    - 'other (<name>, <name>, ...)'
    - 'unsure'

    Assign each algorithm to its most appropriate family from the list above.
    Report only families for which specific algorithm names are identified—do not include a family if no algorithm names are reported for it.
    Do not include empty parentheses or unclear entries such as 'unsure', 'none reported', or blank lists (e.g., 'neural networks ()').
    Only use 'other (<name>, <name>, ...)' if an algorithm cannot be classified into any of the provided families and its specific name(s) are known.

    Do NOT list as algorithm families (omit them or treat as supporting method): hyperparameter optimization or model-selection methods (e.g., grid search, Bayesian optimization); decision-support or ranking methods (e.g., TOPSIS, data envelopment analysis); interpretability or explainability tools (e.g., SHAP, partial dependence plot); general regression or preprocessing methodologies (e.g., response surface methodology, curve-fitting, multivariate adaptive regression splines, ANOVA) unless they are the primary learning model in the study.

  "Prediction target": string  //
    Classify the target variable(s) or property(ies) that the machine learning model predicts or optimizes into high-level categories, and list target name(s) within category(ies).

    Choose only from this controlled vocabulary (use exactly these strings, comma-separated if multiple categories and multiple names):

    - 'mechanical property (<name>, <name>, ...)' (e.g., compressive strength, tensile strength, flexural strength, elastic modulus, bond strength, fracture energy, stress-strain curve, crack width, etc.)

    - 'fresh property (<name>, <name>, ...)' (e.g., slump, slump flow, yield stress, plastic viscosity, setting time, thickening time, buildability, extrudability, formwork lateral pressure, etc.)

    - 'transport property (<name>, <name>, ...)' (e.g., permeability, diffusivity, electrical resistivity, electric flux, chloride diffusion coefficient, water absorption, etc.)

    - 'durability (<name>, <name>, ...)' (e.g., chloride-induced corrosion, carbonation depth, sulfate attack resistance, freeze-thaw resistance, corrosion depth/rate, abrasion depth, rebar mass loss, chloride threshold, alkali-silica expansion, etc.)

    - 'microstructure (<name>, <name>, ...)' (e.g., porosity, phase fractions, packing density, tortuosity, pore solution composition, etc.)

    - 'hydration property (<name>, <name>, ...)' (e.g., hydration degree, hydration rate, hydration heat, etc.)

    - 'thermal property (<name>, <name>, ...)' (e.g., thermal conductivity, thermal diffusivity, specific heat, etc.)

    - 'other (<name>, <name>, ...)'
    - 'unsure'

    Assign each target to its most appropriate category from the list above.
    Report only categories for which specific target names are identified—do not include a category if no target names are reported for it.
    Do not include empty parentheses or unclear entries such as 'unsure', 'none reported', or blank lists (e.g., 'mechanical property ()').
    Only use 'other (<name>, <name>, ...)' if a target cannot be classified into any of the provided categories and its specific name(s) are known.

    List each category at most once per study. Do not repeat the same category label multiple times (e.g., use one 'mechanical property (name1, name2, ...)' not several separate 'mechanical property (...)' entries).

    If the study considers several distinct targets (e.g., compressive strength and slump), include all relevant categories and names.

  "Features used": string  //
    Classify the features (i.e., input variables or descriptors) used in the machine learning model into high-level categories, and list feature name(s) within category(ies).

    Pay attention to the dataset description, statistical summary tables, and model-training section.
    Exclude variables used only for experimental setup but not used as machine learning model inputs.

    Choose only from this controlled vocabulary (use exactly these strings, comma-separated if multiple categories):

    - 'mix proportion (<name>, <name>, ...)'
      (e.g., cement, water, fine aggregate, coarse aggregate, fly ash, slag, admixture, water-to-binder ratio, fiber content, replacement ratio, total powder mass, foam content, molarity or concentration of activator/solution, etc.)

    - 'raw material property (<name>, <name>, ...)'
      (e.g., oxide or chemical composition, loss on ignition, particle size or size distribution, specific gravity, specific surface area, aggregate absorption, fiber length, fiber diameter, fiber aspect ratio, fiber tensile strength, fiber type (when describing material), cement type or grade, cement strength, maximum aggregate size, etc.)

    - 'process parameter (<name>, <name>, ...)'
      (e.g., temperature, humidity, curing time or age, curing regime, mixing procedure, pressure, strain rate, loading rate, exposure time, number of cycles, etc.)

    - 'specimen dimension (<name>, <name>, ...)'
      (e.g., specimen size, shape, geometry, cover thickness, embedment length, rebar or bar diameter, depth, cross-section dimensions, etc.)

    - 'other (<name>, <name>, ...)'
    - 'unsure'

    Assign each feature to its most appropriate category from the list above.
    Report only categories for which specific feature names are identified—do not include a category if no feature names are reported for it.
    Do not include empty parentheses or unclear entries such as 'unsure', 'none reported', or blank lists (e.g., 'mix proportion ()').
    Only use 'other (<name>, <name>, ...)' if a feature cannot be classified into any of the provided categories and its specific name(s) are known.

    Within each category, list representative feature names as they appear in the paper, rewritten in plain language (not abbreviations) when possible.

    **IMPORTANT: List each category at most once per study. Do not repeat the same category label multiple times (e.g., use one 'mix proportion (name1, name2, ...)' not several separate 'mix proportion (name1), mix proportion (name2), ...' entries).**

    If the study considers several distinct features, include all relevant categories and names.
}
```

GENERAL INSTRUCTIONS
- Use commas to separate multiple entries within a field.
- Base every answer only on the provided paper content: title, abstract, keywords, sections, tables, and figures.
- If a field is clearly not reported, return 'unreported'.
- If the information is ambiguous or only weakly implied, return 'unsure'.
- Use 'other (<name>)' only when none of the listed categories applies.
- For 'other (<name>)', replace <name> with short, descriptive phrase(s).
- Avoid using abbreviations or acronyms in the output.
- Do NOT add comments, explanations, or extra fields beyond what the schema specifies.

HOW TO USE THE PAPER CONTENT
- Use the title and abstract to understand the overall problem, materials, and methods.
- Use keywords, sections, tables, and figures to refine or confirm details (e.g., binder systems, specific algorithms, targets, features).
- If different parts of the paper conflict, choose the option most strongly supported by the main text and note uncertainty with 'unsure' when appropriate.

Paper:
```
{paper}
```
"""
