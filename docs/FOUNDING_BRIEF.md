# AETHER
## An Artificial Ecosystem for Transformative Evolutionary Research

**Project status:** Research conception and system design  
**Working title:** AETHER  
**Research direction:** Artificial Life, Digital Evolution, Emergent Complexity

---

# 1. The vision

AETHER is a proposed artificial-life research platform: a simulated world in which digital organisms live, interact, consume resources, reproduce, evolve, learn and modify their environment.

The ambition is not simply to simulate animals or create a game with artificial creatures.

We want to investigate something more fundamental:

**Under what computational and environmental conditions can life-like systems emerge, persist, adapt and develop increasing complexity?**

We want to build an artificial ecosystem that combines three major directions:

1. **Artificial ecosystems:** Organisms interact with one another and their environment, forming ecological relationships.
2. **Digital evolution:** Organisms inherit traits, reproduce, mutate and undergo evolutionary selection.
3. **Emergent artificial life:** Complex structures, behaviours and ecological patterns arise from local interactions rather than being explicitly programmed.

The project should ultimately let us investigate the relationship between evolution, intelligence, learning, environmental feedback and self-organisation.

We are not trying to build everything immediately. We are building a scientific platform that can grow into something ambitious.

# 2. Central research question

Our current proposed central research question is:

> How do interactions between organism-level learning, evolutionary adaptation and environmental modification influence the emergence and persistence of ecological and behavioural complexity in an artificial world?

This is a working question. It should be refined as we study the literature and establish what can be measured experimentally.

## Preliminary hypotheses

- **H1 — Niche construction:** Environmental modification by organisms changes evolutionary trajectories and ecological diversity.
- **H2 — Lifetime learning:** Organisms capable of learning during their lifetimes can adapt differently to changing environments.
- **H3 — Learning and evolution:** Combining inherited neural controllers with lifetime learning produces different evolutionary outcomes from either mechanism independently.
- **H4 — Ecological specialisation:** Ecological interactions can create selection pressures favouring behavioural specialisation.
- **H5 — Environmental feedback:** Certain combinations of environmental feedback and evolutionary mechanisms can sustain greater functional novelty over time.

These are hypotheses to investigate, not conclusions we are assuming to be true.

# 3. Our established design direction

## 3.1 The world: continuous two-dimensional space

We have chosen a continuous 2D world.

Organisms will move through continuous coordinates rather than occupying fixed cells.

However, environmental properties such as nutrients, water, temperature and chemical signals can be represented using discretised spatial grids.

This gives us a useful hybrid architecture:

- Continuous movement and organism positioning.
- Grid-based environmental fields.
- Mathematical models governing physical and environmental processes.
- Local interactions between organisms and their surroundings.

For example, a resource field could evolve according to a reaction-diffusion-style equation:

\[
\frac{\partial R}{\partial t}
=
D_R\nabla^2R+S-C-\lambda R
\]

Where:
- \(R\): Resource concentration.
- \(D_R\): Diffusion coefficient.
- \(S\): Resource generation.
- \(C\): Resource consumption.
- \(\lambda\): Resource decay.

We should distinguish this architecture from continuous cellular automata such as Lenia. They are related artificial-life paradigms, but they are not the same simulation model.

## 3.2 Organisms: hybrid architecture

We have chosen hybrid organisms combining:

- Inherited genetic information.
- Developmental mechanisms.
- Physical and metabolic characteristics.
- Behavioural controllers.
- Potentially evolving neural architectures.
- Memory and lifetime learning.

The conceptual developmental pipeline is:

**Genotype → Development → Phenotype → Behaviour**

The genome should eventually encode modular information about:

- Morphology.
- Metabolism.
- Resource acquisition.
- Neural architecture.
- Developmental rules.
- Reproduction and other biological characteristics.

We should avoid designing an enormous genome before we understand the basic simulation.

## 3.3 Overall ambition

We want to investigate all three of these goals:

1. Sophisticated artificial ecosystems.
2. Open-ended evolution and increasing complexity.
3. Fundamental computational conditions associated with life-like systems.

Importantly, open-ended evolution is a particularly difficult research problem. We should not equate increasing population size, visual complexity or novelty with genuine open-ended evolution.

# 4. The five pillars of AETHER

### Pillar I — Environment

The world should contain spatially distributed environmental properties:

- Nutrients.
- Water.
- Temperature.
- Chemical signals.
- Environmental gradients.
- Disturbances.
- Regenerating resources.

Eventually, organisms should be capable of changing these properties.

### Pillar II — Organisms

Every organism should possess:

- Position and velocity.
- Energy reserves.
- Age and lifespan.
- A genome.
- A phenotype.
- Metabolic processes.
- Sensory capabilities.
- Behaviour.
- Reproductive capabilities.

A preliminary state representation is:

\[
O_i=(p_i,v_i,E_i,a_i,g_i,n_i,m_i)
\]

Where:
- \(p_i\): Position.
- \(v_i\): Velocity.
- \(E_i\): Energy.
- \(a_i\): Age.
- \(g_i\): Genome.
- \(n_i\): Neural controller.
- \(m_i\): Memory.

### Pillar III — Intelligence and behaviour

Organisms should eventually perceive their environment and make decisions.

Potential inputs:

- Nearby nutrient concentrations.
- Internal energy levels.
- Nearby organisms.
- Chemical signals.
- Temperature.
- Previous experiences.

Potential outputs:

- Movement direction.
- Movement speed.
- Feeding.
- Communication.
- Reproduction.
- Other interactions.

We want to investigate increasingly sophisticated controllers:

1. Simple inherited behavioural rules.
2. Small neural networks.
3. Evolved neural architectures.
4. Recurrent networks and memory.
5. Lifetime learning and plasticity.
6. Potentially more sophisticated learning mechanisms.

We should not hardcode desirable behaviours through artificial reward functions and then claim that those behaviours emerged naturally.

### Pillar IV — Evolution

Evolution should involve:

- Reproduction.
- Mutation.
- Inheritance.
- Natural selection.
- Genetic diversity.
- Lineage tracking.
- Potential speciation.
- Changes in population characteristics over generations.

We should eventually investigate both genetic evolution and the interaction between evolution and lifetime learning.

### Pillar V — Ecology

The world should develop ecological relationships.

Potential interactions include:

- Competition.
- Predation.
- Resource sharing.
- Parasitism.
- Symbiosis.
- Cooperation.
- Niche differentiation.
- Environmental modification.

These should emerge from organism properties and interactions rather than being manually assigned wherever possible.

# 5. Mathematical foundations

A preliminary metabolic model:

\[
E_{t+1}
=
E_t+E_{\text{acquired}}
-E_{\text{metabolism}}
-E_{\text{movement}}
-E_{\text{reproduction}}
\]

This creates a fundamental constraint: organisms must acquire sufficient energy to survive and reproduce.

We will need mathematical models for:

- Movement and physical interactions.
- Resource diffusion and regeneration.
- Metabolism and energy expenditure.
- Growth and development.
- Reproduction.
- Mutation and inheritance.
- Neural activity and learning.
- Ecological interactions.

We should implement mathematical models ourselves wherever that helps scientific understanding, but we are not restricting ourselves to any particular programming style or library.

# 6. Research programmes

We have identified four major research programmes.

## Programme 1 — Evolutionary and ecological foundations

Build the first functioning ecosystem.

Investigate:
- Population dynamics.
- Resource competition.
- Reproduction.
- Evolutionary adaptation.
- Genetic diversity.
- Ecological stability.

## Programme 2 — Environmental feedback and niche construction

Investigate how organisms alter their surroundings and how those alterations affect subsequent generations.

Questions:
- Can environmental modification create new evolutionary pressures?
- Can organisms construct niches that benefit their descendants?
- Can environmental feedback produce ecological dependencies?
- Can environmental modification promote or reduce diversity?

## Programme 3 — Learning and evolutionary adaptation

Introduce neural controllers and lifetime learning.

Investigate:
- Whether learning improves adaptation.
- Whether learned behaviours influence evolutionary selection.
- Whether learning and inherited behaviour complement or compete with one another.
- Whether learning changes behavioural diversity.

## Programme 4 — Open-ended evolutionary dynamics

Investigate the emergence and persistence of novelty.

Potential questions:
- Does the system continue generating new functional behaviours?
- Does complexity plateau?
- Do ecological interactions sustain evolutionary innovation?
- What mechanisms produce evolutionary stagnation?
- Can new ecological niches repeatedly emerge?

# 7. First flagship experiment: Niche construction

Our proposed first major experiment investigates whether environmental modification by organisms changes evolutionary trajectories.

We have outlined four experimental conditions:

| Condition | Description |
|---|---|
| A | Organisms cannot modify the environment. |
| B | Organisms can modify the environment. |
| C | Environmental feedback is externally simulated without organism-driven modification. |
| D | Organisms modify the environment, with feedback and inherited consequences. |

The purpose is to distinguish the effects of environmental modification from the effects of environmental feedback more generally.

All conditions should have comparable initial populations, resource budgets and simulation parameters wherever possible.

We should use multiple independent random seeds, appropriate controls and statistical analysis.

Potential measurements:

- Population size over time.
- Extinction rates.
- Genetic diversity.
- Behavioural diversity.
- Resource distribution.
- Ecological interaction networks.
- Lineage persistence.
- Evolutionary innovation.
- Environmental changes over generations.

We must define each metric operationally before interpreting results.

# 8. Measuring complexity

We do not want to make the mistake of treating complexity as one vague number.

We should investigate multiple dimensions:

**Population complexity**
- Number of species or distinct lineages.
- Population distribution.
- Population stability.

**Genetic complexity**
- Genetic diversity.
- Mutation patterns.
- Phylogenetic structure.

**Behavioural complexity**
- Diversity of behavioural strategies.
- Behavioural specialisation.
- Adaptability to environmental changes.

**Ecological complexity**
- Food-web structure.
- Interaction-network topology.
- Niche differentiation.
- Interdependence.

**Evolutionary innovation**
- Novel functional traits.
- New behavioural strategies.
- New ecological roles.

We should be especially careful about claiming open-ended evolution. Sustained novelty, functional improvement, diversity and complexity are related but distinct concepts.

# 9. Proposed technical architecture

We are not restricting ourselves to minimal dependencies. We can use established libraries and tools where they improve the project.

| Component | Proposed technology |
|---|---|
| Core simulation | Python |
| Numerical computation | NumPy, SciPy, JAX |
| Neural controllers | PyTorch |
| Network analysis | NetworkX |
| Data analysis | Pandas |
| Experiment tracking | MLflow |
| Backend | FastAPI |
| Frontend | React |
| Visualisation | Three.js |
| Database | PostgreSQL |
| Large simulation datasets | Parquet |

These are proposed technologies, not immutable decisions.

A crucial architectural principle:

**The simulation engine must be independent of the visualisation layer.**

We need to be able to run experiments without rendering every frame. This is essential for large-scale simulations, reproducibility and scientific analysis.

## Proposed repository structure

```text
aether/
│
├── simulation/
│   ├── world/
│   ├── environment/
│   ├── physics/
│   └── scheduler/
│
├── organisms/
│   ├── metabolism/
│   ├── perception/
│   ├── behaviour/
│   └── reproduction/
│
├── genetics/
│   ├── genome/
│   ├── mutation/
│   ├── inheritance/
│   └── development/
│
├── intelligence/
│   ├── controllers/
│   ├── learning/
│   └── memory/
│
├── ecology/
│   ├── interactions/
│   ├── food_web/
│   └── niche_construction/
│
├── evolution/
│   ├── selection/
│   ├── speciation/
│   └── phylogeny/
│
├── experiments/
│   ├── protocols/
│   ├── baselines/
│   └── analysis/
│
├── visualization/
│   └── frontend/
│
└── tests/
```

# 10. Development philosophy

We want AETHER to be scientifically meaningful, not merely visually impressive.

Our development should follow six milestones.

### Milestone 1 — The universe

Create the world, spatial representation, environmental fields, simulation clock and basic physical interactions.

**Acceptance criterion:** A reproducible, headless simulation of a functioning environment.

### Milestone 2 — Primitive life

Introduce organisms with energy, movement, perception, resource acquisition and survival constraints.

**Acceptance criterion:** Organisms can survive and die according to their internal state and environmental conditions.

### Milestone 3 — Darwinian evolution

Introduce reproduction, mutation and inheritance.

**Acceptance criterion:** Traits are inherited, variation occurs and selection can produce measurable changes across generations.

### Milestone 4 — Ecological interactions

Introduce competition, interactions and environmental modification.

**Acceptance criterion:** Multiple interacting populations can generate measurable ecological dynamics.

### Milestone 5 — Evolving intelligence

Introduce neural controllers, behavioural evolution and eventually lifetime learning.

**Acceptance criterion:** Behavioural differences can be measured, inherited where appropriate and evaluated across controlled experiments.

### Milestone 6 — Evolutionary research

Run large-scale experiments, analyse long-term dynamics and investigate novelty, complexity and evolutionary persistence.

**Acceptance criterion:** Reproducible experiments with clearly defined metrics and defensible interpretations.

Each milestone should have unit tests, integration tests and scientific acceptance criteria before we expand the system.

# 11. Existing research foundations

These are some of the research directions and papers we have already identified. They should form the beginning of a proper literature review.

1. **Lenia: Biology of Artificial Life (2019)** — Bert Wang-Chak Chan. A continuous cellular automaton demonstrating diverse life-like patterns and self-organising structures.

2. **Lenia and Expanded Universe (2020)** — Explores extensions to Lenia, including multiple kernels and channels, genetic search and more complex behaviours.

3. **Digital Evolution for Ecology Research: A Review (2021)** — Reviews digital evolution systems such as Avida and Polyworld and discusses their use in ecological research.

4. **Towards Large-Scale Simulations of Open-Ended Evolution in Continuous Cellular Automata (2023)** — Investigates large-scale evolutionary simulations in continuous cellular automata using JAX.

5. **Self-Reproduction and Evolution in Cellular Automata: 25 Years After Evoloops (2024)** — Reviews research on self-reproduction and evolution in cellular automata.

6. **Flow-Lenia (2025)** — Investigates a mass-conservative extension of Lenia, with spatially localised patterns, multispecies simulations and evolutionary activity.

7. **Towards Origins of Virtual Artificial Life (2025)** — Discusses approaches to integrating autonomous organisms, evolving environments, energy and entropy models, and open-ended processes.

Related research areas to investigate:
- Artificial Life.
- Digital Evolution.
- Evolutionary Computation.
- Reaction-Diffusion Systems.
- Niche Construction Theory.
- Embodied Intelligence.
- Neuroevolution.
- Developmental Systems.
- Self-Organisation.
- Origin-of-Life Research.

We must conduct a systematic literature review before making claims about what is novel. Artificial life is an active field, and simply combining continuous space, evolution and learning is not automatically a research contribution.

# 12. Important decisions still open

We have not yet finalised the initial organism design.

The following choices were presented for discussion:

**Energy acquisition**
- Chemical-like metabolism: consume nutrients and convert them into energy.
- Photosynthetic: harvest energy from an environmental field.
- Hybrid: organisms can potentially evolve different energy acquisition strategies.

**Reproduction**
- Asexual reproduction with mutation.
- Sexual reproduction with recombination.
- Both, potentially allowing reproductive strategies to evolve.

**Behaviour**
- Simple inherited behavioural rules.
- Evolved neural controllers from the beginning.
- Neural controllers with lifetime learning from the beginning.
- Progressive development: simple rules first, then neural evolution and learning.

**Environment**
- Stable environment with regenerating resources.
- Dynamic resources, gradients and disturbances.
- Organisms substantially modify and reshape their environment.

A sensible initial approach would be to begin with interpretable mechanisms and introduce complexity progressively. However, the final decision should follow the research question and experimental requirements.

# 13. What we want from the project

AETHER should eventually become:

- A functioning artificial-life simulation.
- A research platform for controlled experiments.
- A visual environment in which life-like systems can be observed.
- A framework for investigating evolution, ecology, learning and self-organisation.
- A foundation for independent research and potentially publishable scientific work.

The engineering platform is a means to an end. The scientific questions and experiments are the actual heart of the project.

We should be ambitious about the questions but disciplined about the evidence.

---

# 14. Instructions for continuing this project

The next ChatGPT conversation should treat this document as the project's founding brief.

Do not restart the brainstorming process or discard the decisions already made.

Instead:

1. Review the proposed research direction critically.
2. Identify conceptual weaknesses, missing scientific foundations and architectural risks.
3. Continue the literature review, distinguishing established work from genuine research gaps.
4. Finalise the initial organism model.
5. Develop a rigorous mathematical and computational specification.
6. Design the first minimum viable simulation.
7. Define measurable acceptance criteria and experimental protocols.
8. Begin implementation incrementally.

The user is a computer science student who is genuinely interested in pursuing artificial life as a serious independent research project. They are willing to learn unfamiliar mathematics, biology, computational modelling and machine learning as required.

Do not artificially constrain the ambition based on an arbitrary timeline.

At the same time, do not encourage building an enormous, untestable simulation all at once. Prioritise interpretable systems, controlled experiments, reproducibility and scientific rigour.

**The guiding principle of AETHER:**

*We are not programming life to behave intelligently. We are building a world in which we can investigate how life-like behaviour, adaptation and complexity can emerge.*

**End of founding brief.**