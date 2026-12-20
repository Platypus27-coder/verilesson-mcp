# Clean Windows Conda verification

Tested on 20 December 2026 from source commit `510a38b` using a fresh Conda environment with Python 3.11.18. All 68 versions in `requirements.lock` matched and `pip check` passed. The full pytest suite passed 206 tests in 53.29 seconds.

- **Offline lesson generation (29/29).** Four MCP servers generated each lesson in MOCK mode. The matrix checked lesson timing, quiz grading, a single correct choice for each multiple-choice question, curriculum mapping and draft PowerPoint layout.
- **READY service (29/29).** Studio rejected each unreviewed deck. After all content and slide approvals were recorded in a separate local review database, Studio exported twelve READY slides per topic.
- **Studio in Edge (7/7 selected topics).** The browser run created a lesson, graded a wrong and a correct answer, checked the curriculum link, approved each item and slide, downloaded the PowerPoint and confirmed that requesting changes locked export again. All seven downloaded decks passed the layout check and showed READY on each slide. Rows without an Edge result were verified through the two automated checks above.

## Results by topic

| Subject | Studio lesson | Class profile | Minutes | Generation and quiz | READY service | Edge |
| --- | --- | --- | ---: | --- | --- | --- |
| Mathematics | Quadratic functions · PEP Grade 9 | Mixed | 45 | Pass | Pass | Pass |
| Mathematics | Quadratic equations | Foundation | 40 | Pass | Pass | Pass |
| Mathematics | Differentiation and applications | Extended | 50 | Pass | Pass | Pass |
| Mathematics | Straight lines | Foundation | 60 | Pass | Pass | Not run |
| Mathematics | Arithmetic and geometric sequences | Mixed | 40 | Pass | Pass | Not run |
| Mathematics | Exponentials and logarithms | Extended | 45 | Pass | Pass | Not run |
| Mathematics | Equations of circles | Foundation | 50 | Pass | Pass | Not run |
| Mathematics | Trigonometry and triangle area | Mixed | 60 | Pass | Pass | Not run |
| Mathematics | Permutations and combinations | Extended | 40 | Pass | Pass | Not run |
| Mathematics | Probability of combined events | Foundation | 45 | Pass | Pass | Pass |
| Mathematics | Measures of dispersion | Mixed | 50 | Pass | Pass | Not run |
| Mathematics | Functions and quadratic graphs | Foundation | 40 | Pass | Pass | Not run |
| Mathematics | Polynomial division and factor theorems | Mixed | 45 | Pass | Pass | Not run |
| Mathematics | Direct, inverse and joint variation | Foundation | 60 | Pass | Pass | Not run |
| Mathematics | Line and parabola intersections | Extended | 50 | Pass | Pass | Not run |
| Mathematics | Function graph transformations | Extended | 45 | Pass | Pass | Not run |
| Mathematics | Linear and quadratic inequalities | Mixed | 40 | Pass | Pass | Not run |
| Mathematics | Circle theorems | Foundation | 50 | Pass | Pass | Not run |
| Mathematics | Loci and perpendicular bisectors | Mixed | 60 | Pass | Pass | Not run |
| Physics | Speed and acceleration | Extended | 60 | Pass | Pass | Not run |
| Physics | Net force and Newton’s second law | Extended | 40 | Pass | Pass | Pass |
| Physics | Frequency, wavelength and wave speed | Foundation | 45 | Pass | Pass | Not run |
| Physics | Direct-current circuits | Mixed | 50 | Pass | Pass | Not run |
| Chemistry | Atomic structure, isotopes and ions | Extended | 60 | Pass | Pass | Not run |
| Chemistry | The mole and chemical equations | Foundation | 40 | Pass | Pass | Not run |
| Chemistry | Concentration and dilution | Mixed | 45 | Pass | Pass | Pass |
| Biology | Mendelian inheritance in peas | Extended | 50 | Pass | Pass | Not run |
| Biology | Photosynthesis and light-response data | Foundation | 60 | Pass | Pass | Pass |
| Biology | Energy transfer in food chains | Mixed | 40 | Pass | Pass | Not run |

The class profile and duration columns describe the generation matrix. Edge used 50 minutes for the default quadratics lesson and 52 minutes for the other six lessons.

## Reproduce the automated checks

Follow the [Windows setup in the README](../README.md), then run these from the repository root.

```powershell
python -m pip check
python -m pytest -q
python -m docs.review_phase3b
```

The matrix command generates and audits the draft lessons through the same backend as Studio. The READY and Edge columns record separate review and export checks for this run. Reviews used synthetic reviewer identities. These results cover offline software behavior and do not measure live provider performance or classroom outcomes.
