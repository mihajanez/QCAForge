# QCAForge 
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Build and Test](https://github.com/mihajanez/QCAForge/actions/workflows/ci.yaml/badge.svg)](https://github.com/mihajanez/QCAForge/actions/workflows/ci.yaml)

**QCAForge** is a desktop application for designing, simulating and analysing binary, ternary and quaternary quantum-dot cellular automata (QCA). It is built with Tauri, Svelte and Rust and uses the simulation core QCACore of [QCASim](https://github.com/mihajanez/QCASim), so designs and results are interchangeable with the `qca-sim` command-line tool and its Python scripts.

## Features

### Design
Create QCA structures in an interactive visual designer:

![QCA Circuit Design](assets/design.gif)

- Cell architectures with any number of quantum dots per cell (binary four-dot and ternary eight-dot cells), several layers per design
- Standard cells in four clock zones, input, output and fixed-polarization cells, cell labels
- Logic modality per design: binary, ternary or quaternary. Eight-dot cells have four states (A, B, C, D); ternary logic treats the two zero states C and D as one value, quaternary logic keeps them apart
- Designs saved in the open, documented QCD format; figure export of layouts as JPEG, SVG or PDF
- **QCADesigner interoperability**: QCADesigner and QCADesigner-E designs (`.qca`) open directly (File → Open design) and designs with four-dot cells are written back with *Save as* or *File → Export to QCADesigner (.qca)*, so the same layout can be simulated and compared in both tools; imported designs get QCADesigner's default bistable and coherence vector settings, with which QCAForge's bistable and coherence vector models give the results of QCADesigner's bistable and coherence vector engines on the QCADesigner-E example circuits ([validation](https://github.com/mihajanez/QCASim/tree/master/validation/qcadesigner))

### Simulation
- Built-in simulation models: the bistable approximation, the time-dependent coherence vector model and the quantum-mechanical ICHA model (intercellular Hartree approximation); settings dialogs are generated from the options of each model, e.g. the cell update order of the ICHA model
- All input combinations or a custom input sequence (editable table, CSV import and export) for sequential circuits
- Simulation in the background with progress reporting; results saved as self-contained QCS files
- Large designs use several cores in one simulation, with results identical for any number of cores; the ICHA model computes only the ground state of each cell (3-40 times faster than QCAForge 1.1)
- Physically consistent quasi-static switching: hold-phase latching (ICHA, bistable and coherence vector models) and time sub-steps between the recorded samples (ICHA and bistable models), so that results do not depend on the cell update order or the time resolution
- Design check before every simulation: overlapping cells and overlapping quantum dots, cells that nothing can drive (no neighbour, or none in the same or the previous clock zone), clock phases and inputs and outputs
- Every result records how its iterations converged; results with unconverged samples or sub-steps or a diverging integration are flagged when they are opened

### Analysis
Visualize and analyze simulation results:

![QCA Analysis](assets/analyze.gif)

- Signal plot of clock signals and cell polarizations with zooming
- Truth tables with per-cell clock delays
- Export of the clock and cell polarization traces as CSV or as a Value Change Dump (VCD) for waveform viewers
- Structure view of the dot occupancies of all cells, with a timeline that can be scrubbed or played back
- Energy dissipation (coherence vector model): the energy dissipated to the thermal bath per clock cycle and in total, the mean dissipated power and, per cell, the energy dissipated and exchanged with the clock and the neighbouring cells; the estimates agree with QCADesigner-E ([validation](https://github.com/mihajanez/QCASim/tree/master/validation/qcadesigner#energy-dissipation))

### Robustness analysis and HPC
- Export of every numeric geometry, model and clock parameter of a design under a stable identifier
- Sweeps of one or two of these parameters (cell size, dot radius, cell displacement, permittivity, update order, sub-steps, ...), with every variant simulated and scored against the expected logic behaviour (wire, inverter, majority gate, memorizing cell, flip-flops, a finite-state machine for sequential circuits, or the truth table of the nominal design)
- Every point scored at once in each logic modality its inputs cover (binary, ternary and quaternary maps of one quaternary sweep), with its polarization and energy margins
- Variants with overlapping quantum dots are marked physically invalid and not simulated; optional numerical checks resimulate every variant with other update orders and finer time steps and mark numerically sensitive points
- Exhaustive enumeration of single and double cell defects (missing, stuck at A-D) and of every deletion pattern, with a per-cell criticality table
- Clock-zone analysis: move every cell one quarter period earlier or later (which cells' clock zones matter), or simulate every causal clock-zone assignment of the layout in all cell update orders and save the design with an assignment that works in every order
- Monte Carlo studies of random fabrication defects: random displacement and rotation of the cells and missing cells, swept in size over many seeded samples, with yield and confidence intervals from `qca-sim robustness summary --per-x`
- Correctness heat maps and contour plots, per-variant truth tables, merged aggregate maps, CSV and figure export; journal figures and LaTeX tables from run files with QCASim's `scripts/publication.py`
- **Export for cluster**: writes a Slurm job-array job for the [FRIDA](https://docs.rdc.si/) cluster (or any Slurm cluster), run by `qca-sim robustness` with the same engine as the application; see the [HPC guide](https://github.com/mihajanez/QCASim/blob/master/hpc/frida/README.md). Partial results of a running or finished job open together and are merged.
- [`robustness-studies/`](robustness-studies/README.md) contains designs, sweep configurations and results of robustness studies of ternary QCA structures, including campaign tables for HPC clusters.

Example designs (wire, clocked wire, inverter, majority gates, memorizing cell) are in [`examples/`](examples/).

## Download

Installers for Windows (`.exe`) and Linux (`.deb`, `.rpm`, `.AppImage`) are attached to every [release](https://github.com/mihajanez/QCAForge/releases). They are built automatically by the *Deploy QCAForge App* workflow (`.github/workflows/tauri-deploy.yaml`) whenever a version tag `v*` is pushed; the *Build and Test QCAForge App* workflow (`.github/workflows/ci.yaml`) builds the application and runs the frontend and Rust unit tests on every push to `main` and on every pull request. On other platforms, build the application from source as described below.

Releases up to v0.4.0 (2025) are also available from the original repository, [mihoci10/QCAForge](https://github.com/mihoci10/QCAForge/releases).

## Installation & Development

### Prerequisites
- **Node.js** (v18 or higher)
- **Rust** (latest stable)
- **Git**

### Setup Development Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mihajanez/QCAForge.git
   cd QCAForge
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run tauri dev
   ```
   This will launch the application in development mode with hot-reload enabled.

### Simulation core

QCAForge always follows the `master` branch of [QCASim](https://github.com/mihajanez/QCASim): `src-tauri/Cargo.toml` takes the `qca-core` crate from that branch, and the continuous-integration and release builds update it to the newest commit before building. `Cargo.lock` records the commit used for local builds; update it to the newest QCASim with

```bash
npm run update-core        # cargo update -p qca-core
```

The QCACore version and commit of a build are shown under Settings → About.

### Building for Production

```bash
# Build the web frontend
npm run build

# Build the complete desktop application
npm run tauri build
```

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

### Development Guidelines
- Follow TypeScript/JavaScript best practices
- Use Rust formatting standards (`cargo fmt`)
- Write tests for new functionality
- Update documentation as needed

## Acknowledgements

- Special thanks to [@adolenc](https://github.com/adolenc)  for his invaluable testing support and tips on improving the user experience.

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Contact

For questions, suggestions, or support, please open an issue on GitHub or contact the maintainers.
