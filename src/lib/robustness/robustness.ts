import { invoke } from "@tauri-apps/api/core";
import { CellType } from "$lib/Cell";
import type { QCADesign } from "$lib/qca-design";
import type { LogicModality } from "$lib/logic-modality";

export const EVENT_ROBUSTNESS_PROGRESS = "robustnessProgress";
export const EVENT_ROBUSTNESS_POINT = "robustnessPoint";

export const ROBUSTNESS_RUN_FORMAT = "qcaforge-robustness-analysis";
export const ROBUSTNESS_RUN_VERSION = 1;
/** Same file names the QCASim analysis scripts use. */
export const TRUTH_ANALYSIS_CSV = "truth_analysis.csv";
export const ROBUSTNESS_RUN_JSON = "robustness_analysis.json";

export type ExpectedBehavior =
	| "reference"
	| "wire"
	| "inverter"
	| "majority"
	| "memory_cell"
	| "flipflop1"
	| "ternary_flipflop"
	| "fsm";

export interface ExpectedBehaviorInfo {
	id: ExpectedBehavior;
	name: string;
	description: string;
	/** Logic modalities the comparison is defined for (all when missing). */
	modalities?: LogicModality[];
}

/** Comparisons ported from QCASim's `scripts/analyze_truth.py`. */
export const EXPECTED_BEHAVIORS: ExpectedBehaviorInfo[] = [
	{
		id: "reference",
		name: "Nominal design (reference)",
		description:
			"Output cells must match the truth table of the unmodified design.",
	},
	{
		id: "wire",
		name: "Wire",
		description:
			"First column is the input; every other column must repeat it (in quaternary logic C and D must match exactly).",
	},
	{
		id: "inverter",
		name: "Inverter",
		description:
			"First column is the input; the last column must be its inverse (A and B swap; ternary logic keeps C, quaternary logic swaps C and D).",
	},
	{
		id: "majority",
		name: "Majority gate",
		description:
			"Three input columns and one output column. Two equal inputs win; three different inputs give C in ternary logic and the dominant polarization in quaternary logic.",
	},
	{
		id: "memory_cell",
		name: "Memory cell",
		description: "Three columns (X, W, Q); Q must follow W.",
	},
	{
		id: "flipflop1",
		name: "Flip-flop 1",
		description: "Three columns (Flip, G1, Q). Ternary logic only.",
		modalities: ["ternary"],
	},
	{
		id: "ternary_flipflop",
		name: "Ternary T flip-flop with reset",
		description:
			"Three columns (T, R, Q), scored sequentially: R = A resets Q to A; otherwise T = A holds, T = B toggles, T = C clears. Ternary logic only.",
		modalities: ["ternary"],
	},
	{
		id: "fsm",
		name: "Finite-state machine",
		description:
			"Sequential circuits: every row moves a finite-state machine (a built-in one or a JSON specification) to its next state, whose outputs the row must show.",
	},
];

/** A finite-state machine specification (see qca_core::analysis::fsm). */
export interface FsmSpec {
	name?: string;
	inputs: string[];
	outputs: string[];
	states?: string[];
	initial?: string | null;
	mode?: "observed" | "strict";
	transitions: {
		from?: string | string[];
		inputs?: Record<string, string>;
		equal?: [string, string];
		differ?: [string, string];
		next: string;
	}[];
	output?: Record<string, Record<string, string>>;
}

/** Numerical checks of every variant (other update orders, finer time steps). */
export interface SensitivityConfig {
	update_orders?: number[];
	substep_factor?: number | null;
}

export interface SensitivityResult {
	checks: {
		setting: string;
		differing_rows: number;
		unconverged: number;
		error?: string | null;
	}[];
	sensitive: boolean;
}

export interface PointMargins {
	polarization_min: number;
	polarization_mean: number;
	energy_min?: number | null;
	energy_mean?: number | null;
}

export interface DefectCellInfo {
	ordinal: number;
	index: { layer: number; cell: number };
	label?: string | null;
	position: [number, number];
}

/** A cell that the clock-zone parameters can move (QCACore 1.6). */
export interface ZoneCellInfo {
	ordinal: number;
	index: { layer: number; cell: number };
	label?: string | null;
	position: [number, number];
	/** Clock zone in the original layout (0-3). */
	zone: number;
	/** Zone counted along the signal path from the inputs. */
	absolute_zone: number;
	predecessors?: number[];
	is_output: boolean;
}

/** A causal clock-zone assignment of the movable cells. */
export interface ZoneAssignment {
	ordinal: number;
	absolute_zones: number[];
	changed: number;
	original?: boolean;
	output_latency: number;
}

export interface ZoneSearchInfo {
	cells: ZoneCellInfo[];
	assignments: ZoneAssignment[];
}

/** The movable cells and causal clock-zone assignments of a design. */
export function zoneSearchInfo(qcaDesign: QCADesign): Promise<ZoneSearchInfo> {
	return invoke("zone_search_info", { qcaDesign });
}

/** Names of the values of `defects.kind`. */
export const DEFECT_TYPE_NAMES = [
	"missing",
	"stuck at A",
	"stuck at B",
	"stuck at C",
	"stuck at D",
];

/** Default smallest gap between dot surfaces (nm) of a valid variant. */
export const DEFAULT_MIN_DOT_CLEARANCE = 0;

export interface TruthTableThresholds {
	clock: number;
	logical: number;
	value: number;
}

/** Defaults of `qca-sim truth`, which the scripts use. */
export const DEFAULT_THRESHOLDS: TruthTableThresholds = {
	clock: 0.05,
	logical: 0.05,
	value: 0.8,
};

export interface SweepAxisConfig {
	parameter: string;
	values: number[];
}

export interface RobustnessConfig {
	x_axis: SweepAxisConfig;
	y_axis: SweepAxisConfig | null;
	expected_behavior: ExpectedBehavior;
	cell_clock_delays: Record<string, number>;
	thresholds: TruthTableThresholds;
	output_dir: string | null;
	base_name: string;
	designer_properties: unknown;
	max_threads: number | null;
	/** Only this slice of the sweep (set by `qca-sim robustness run --slice`). */
	slice?: SweepSlice | null;
	/** Smallest gap between dot surfaces (nm); null turns the check off. */
	min_dot_clearance?: number | null;
	sensitivity?: SensitivityConfig;
	fsm?: FsmSpec | null;
}

/** Every `count`-th point of the sweep grid, starting at point `index`. */
export interface SweepSlice {
	index: number;
	count: number;
}

/** Provenance of a slice of a run computed on a cluster. */
export interface RunSliceInfo {
	index: number;
	count: number;
	points: number;
	duration_ms: number;
	host?: string;
	job_id?: string;
}

export interface TruthTableData {
	rows: (string | null)[][];
}

export interface SweepPoint {
	ix: number;
	iy: number;
	x: number;
	y: number | null;
	accuracy: number | null;
	error: string | null;
	truth_table: TruthTableData | null;
	row_accuracy: number[];
	design_file: string | null;
	simulation_file: string | null;
	duration_ms: number;
	unconverged_samples?: number;
	unconverged_substeps?: number;
	/** Unconverged samples inside a clock window an output is read from. */
	unconverged_read_samples?: number;
	/** Why the variant is physically invalid (not simulated). */
	invalid?: string | null;
	/** Accuracy in each logic modality the inputs cover. */
	modality_accuracy?: Partial<Record<LogicModality, number>>;
	margins?: PointMargins | null;
	sensitivity?: SensitivityResult | null;
}

export interface RobustnessColumn {
	label: string;
	is_output: boolean;
}

export interface RobustnessResult {
	config: RobustnessConfig;
	model_id: string;
	logic_modality?: LogicModality | null;
	nominal_x: number;
	nominal_y: number | null;
	columns: RobustnessColumn[];
	reference_truth_table: TruthTableData | null;
	points: SweepPoint[];
	cancelled: boolean;
	duration_ms: number;
	defect_cells?: DefectCellInfo[];
	zone_cells?: ZoneCellInfo[];
	zone_assignments?: ZoneAssignment[];
}

export interface RobustnessProgress {
	completed: number;
	total: number;
	fraction: number;
}

export interface AxisInfo {
	parameter: string;
	name: string;
	unit?: string;
	values: number[];
	nominal?: number;
}

/** A finished, running or imported analysis as shown by the GUI. */
export interface RobustnessRun {
	format: typeof ROBUSTNESS_RUN_FORMAT;
	version: number;
	name: string;
	created_at: string;
	model_id?: string;
	x: AxisInfo;
	y: AxisInfo | null;
	expected_behavior?: ExpectedBehavior;
	/** Logic modality the truth tables were read and scored in (missing in older runs). */
	logic_modality?: LogicModality;
	config?: RobustnessConfig;
	columns: RobustnessColumn[];
	reference_truth_table: TruthTableData | null;
	points: SweepPoint[];
	cancelled: boolean;
	duration_ms: number;
	/** Set when the run was merged from truth_analysis.csv files. */
	source_files?: string[];
	/** Sum of the simulation times of all points. */
	cpu_ms?: number;
	/** The slices (cluster array tasks) a merged run was combined from. */
	slices?: RunSliceInfo[];
	/** The cells `defects.cell` selects (defect enumerations). */
	defect_cells?: DefectCellInfo[];
	/** The movable cells of `zones.cell` and `zones.assignment`. */
	zone_cells?: ZoneCellInfo[];
	/** The assignments `zones.assignment` selects. */
	zone_assignments?: ZoneAssignment[];
}

export interface MergedRuns {
	run: RobustnessRun;
	runs: number;
	points: number;
	duplicates: number;
	missing: number;
}

/**
 * Merges run files of one sweep, e.g. the partial results
 * (`run.part-<k>-of-<N>.json`) of the tasks of a cluster job array.
 */
export function mergeRunFiles(
	contents: string[],
	name: string,
): Promise<MergedRuns> {
	return invoke("merge_robustness_runs", { contents, name });
}

/** Files of a cluster job folder: see `hpc/frida/README.md` in QCASim. */
export const CLUSTER_DESIGN_FILE = "design.qcd";
export const CLUSTER_CONFIG_FILE = "sweep.json";
export const CLUSTER_SUBMIT_FILE = "submit.sh";
export const CLUSTER_README_FILE = "README.txt";

export interface ClusterJobOptions {
	name: string;
	points: number;
	cpusPerTask: number;
	tasks: number;
	partition: string;
	timeLimit: string;
}

/** The sweep configuration as `qca-sim robustness run` reads it. */
export function clusterConfig(config: RobustnessConfig): object {
	const { designer_properties, max_threads, output_dir, slice, ...rest } = config;
	return rest;
}

/** Default number of array tasks: about four points per CPU. */
export function defaultClusterTasks(points: number, cpusPerTask: number): number {
	const tasks = Math.ceil(points / (4 * Math.max(1, cpusPerTask)));
	return Math.max(1, Math.min(points, tasks, 1000));
}

function shellQuote(value: string): string {
	return `'${value.replace(/'/g, `'"'"'`)}'`;
}

export function clusterSubmitScript(options: ClusterJobOptions): string {
	return `#!/usr/bin/env bash
# Submits this robustness sweep to a Slurm cluster (FRIDA, https://docs.rdc.si/).
# Written by QCAForge; see hpc/frida/README.md in QCASim
# (https://github.com/mihajanez/QCASim/tree/master/hpc/frida).
#
#   ./submit.sh                 # with the settings below
#   ./submit.sh -t 08:00:00     # further options are passed to submit-sweep.sh
set -euo pipefail
cd "$(dirname "\${BASH_SOURCE[0]}")"
QCASIM_HPC=\${QCASIM_HPC:-$HOME/QCASim/hpc/frida}
exec "$QCASIM_HPC/submit-sweep.sh" \\
    --name ${shellQuote(options.name)} \\
    --tasks ${options.tasks} \\
    --cpus ${options.cpusPerTask} \\
    --partition ${shellQuote(options.partition)} \\
    --time ${shellQuote(options.timeLimit)} \\
    "$@" \\
    ${CLUSTER_DESIGN_FILE} ${CLUSTER_CONFIG_FILE}
`;
}

export function clusterReadme(options: ClusterJobOptions): string {
	return `Robustness sweep "${options.name}" for a Slurm cluster (exported by QCAForge)

${options.points} design variants, split into ${options.tasks} array task(s) with ${options.cpusPerTask} CPU(s) each.

  ${CLUSTER_DESIGN_FILE}   nominal design
  ${CLUSTER_CONFIG_FILE}   sweep configuration (qca-sim robustness run)
  ${CLUSTER_SUBMIT_FILE}    submits the sweep with hpc/frida/submit-sweep.sh

On FRIDA (once: git clone https://github.com/mihajanez/QCASim ~/QCASim && ~/QCASim/hpc/frida/install.sh):

  scp -r <this folder> login-frida.rdc.si:/shared/workspace/<account>/
  ssh login-frida.rdc.si
  cd /shared/workspace/<account>/<this folder> && ./submit.sh

The merged result is written to <run directory>/run.json; copy it back and open it in
QCAForge (Robustness -> Open results). Partial results (parts/run.part-*.json) can be
opened together as well; QCAForge merges them.

Without a cluster, the same sweep runs on any computer with
  qca-sim robustness run ${CLUSTER_DESIGN_FILE} ${CLUSTER_CONFIG_FILE} -o run.json
`;
}

/**
 * Inclusive `start:stop:step` range, the syntax the Python scripts use.
 * Returns an error message for an invalid range.
 */
export function rangeValues(
	start: number,
	stop: number,
	step: number,
	wholeNumbers = false,
): number[] | string {
	if (![start, stop, step].every(Number.isFinite))
		return "Enter a start, stop and step value.";
	if (start === stop) return [wholeNumbers ? Math.round(start) : start];
	if (step <= 0) return "Step must be positive.";
	if (stop < start) return "Stop must not be smaller than start.";
	const count = Math.floor((stop - start) / step + 1e-9) + 1;
	if (count > 10_000) return "Too many values (maximum 10000).";
	const values = Array.from({ length: count }, (_, i) => {
		const value = start + i * step;
		return wholeNumbers
			? Math.round(value)
			: Math.round(value * 1e9) / 1e9;
	});
	return [...new Set(values)];
}

/** Input/output cells in truth table column order (as the simulation stores them). */
export function getStoredColumns(design: QCADesign): RobustnessColumn[] {
	const columns: RobustnessColumn[] = [];
	design.layers.forEach((layer, l) =>
		layer.cells.forEach((cell, c) => {
			if (cell.typ === CellType.Input || cell.typ === CellType.Output) {
				columns.push({
					label: cell.label || `${l}-${c}`,
					is_output: cell.typ === CellType.Output,
				});
			}
		}),
	);
	return columns;
}

/** Whether the comparison is defined for a design's logic modality. */
export function supportsModality(
	behavior: ExpectedBehavior,
	modality: LogicModality,
): boolean {
	const info = EXPECTED_BEHAVIORS.find((b) => b.id === behavior);
	return !info?.modalities || info.modalities.includes(modality);
}

/** Mirrors ExpectedBehavior::validate_columns in robustness.rs. */
export function validateColumns(
	behavior: ExpectedBehavior,
	columns: RobustnessColumn[],
): string | undefined {
	const n = columns.length;
	switch (behavior) {
		case "reference":
			return columns.some((c) => c.is_output)
				? undefined
				: "The design needs at least one output cell.";
		case "wire":
		case "inverter":
			return n >= 2
				? undefined
				: "Needs at least 2 input/output cells (input first).";
		case "majority":
			return n === 4
				? undefined
				: `Needs exactly 4 input/output cells, the design has ${n}.`;
		case "memory_cell":
		case "flipflop1":
		case "ternary_flipflop":
			return n === 3
				? undefined
				: `Needs exactly 3 input/output cells, the design has ${n}.`;
		case "fsm":
			return n >= 1 ? undefined : "The design needs input/output cells.";
	}
}

/** Mirrors FsmSpec::compile: the labels the machine uses must be columns. */
export function validateFsm(
	spec: FsmSpec | null | undefined,
	columns: RobustnessColumn[],
): string | undefined {
	if (!spec) return "Choose a built-in machine or load a specification.";
	const labels = new Set(columns.map((c) => c.label));
	const missing = [...spec.inputs, ...spec.outputs].filter((l) => !labels.has(l));
	if (missing.length)
		return `The machine uses ${missing.join(", ")}, which ${missing.length === 1 ? "is" : "are"} not an input/output label of the design.`;
	return undefined;
}

/** Built-in finite-state machines of QCACore. */
export function builtinFsmSpecs(): Promise<[string, FsmSpec][]> {
	return invoke("builtin_fsm_specs");
}

export function runRobustnessAnalysis(
	qcaDesign: QCADesign,
	config: RobustnessConfig,
): Promise<RobustnessResult> {
	return invoke("run_robustness_analysis", { qcaDesign, config });
}

export function cancelRobustnessAnalysis(): Promise<void> {
	return invoke("cancel_robustness_analysis");
}

export function formatNumber(value: number | null | undefined): string {
	if (value === null || value === undefined || !Number.isFinite(value))
		return "–";
	if (value !== 0 && (Math.abs(value) >= 1e5 || Math.abs(value) < 1e-3))
		return value.toExponential(3).replace(/\.?0+e/, "e");
	return String(Math.round(value * 1e4) / 1e4);
}

export function formatAxisLabel(axis: AxisInfo | null | undefined): string {
	if (!axis) return "";
	return axis.unit ? `${axis.name} (${axis.unit})` : axis.name;
}

// ---------------------------------------------------------------------------
// CSV compatibility with analyze_truth.py / visualize_truth.py
// ---------------------------------------------------------------------------

/** `x_coord,y_coord,accuracy`, as written by analyze_truth.py. */
export function runToCsv(run: RobustnessRun): string {
	const lines = ["x_coord,y_coord,accuracy"];
	for (const point of run.points) {
		if (point.accuracy === null) continue;
		lines.push(`${point.x},${point.y ?? 0},${point.accuracy}`);
	}
	return lines.join("\n") + "\n";
}

function parseCsv(content: string): { x: number; y: number; accuracy: number }[] {
	const lines = content.split(/\r?\n/).filter((line) => line.trim());
	if (lines.length === 0) throw new Error("The file is empty.");
	const header = lines[0].split(",").map((h) => h.trim());
	const xi = header.indexOf("x_coord");
	const yi = header.indexOf("y_coord");
	const ai = header.indexOf("accuracy");
	if (xi < 0 || yi < 0 || ai < 0)
		throw new Error(
			"Expected the columns x_coord, y_coord and accuracy (truth_analysis.csv).",
		);
	return lines.slice(1).map((line) => {
		const cols = line.split(",");
		return {
			x: parseFloat(cols[xi]),
			y: parseFloat(cols[yi]),
			accuracy: parseFloat(cols[ai]),
		};
	});
}

/**
 * Merges truth_analysis.csv files the way visualize_truth.py does: the
 * accuracies of every file are multiplied per (x, y) coordinate.
 */
export function mergeCsvFiles(
	files: { name: string; content: string }[],
): { run: RobustnessRun; warnings: string[] } {
	const byCoord = new Map<string, { x: number; y: number; values: number[] }>();
	for (const file of files) {
		for (const row of parseCsv(file.content)) {
			if (![row.x, row.y, row.accuracy].every(Number.isFinite)) continue;
			const key = `${row.x}|${row.y}`;
			const entry = byCoord.get(key) ?? { x: row.x, y: row.y, values: [] };
			entry.values.push(row.accuracy);
			byCoord.set(key, entry);
		}
	}
	const warnings: string[] = [];
	const entries = [...byCoord.values()];
	const missing = entries.filter((e) => e.values.length < files.length);
	if (missing.length > 0)
		warnings.push(
			`${missing.length} coordinate(s) are missing from some files; their accuracy is the product of the available values.`,
		);
	if (entries.length === 0) throw new Error("No data rows found.");

	const xs = [...new Set(entries.map((e) => e.x))].sort((a, b) => a - b);
	const ys = [...new Set(entries.map((e) => e.y))].sort((a, b) => a - b);
	const points: SweepPoint[] = entries.map((e) => ({
		ix: xs.indexOf(e.x),
		iy: ys.indexOf(e.y),
		x: e.x,
		y: ys.length > 1 ? e.y : null,
		accuracy: e.values.reduce((a, b) => a * b, 1),
		error: null,
		truth_table: null,
		row_accuracy: [],
		design_file: null,
		simulation_file: null,
		duration_ms: 0,
	}));
	return {
		run: {
			format: ROBUSTNESS_RUN_FORMAT,
			version: ROBUSTNESS_RUN_VERSION,
			name: files.map((f) => f.name).join(" × "),
			created_at: new Date().toISOString(),
			x: { parameter: "x_coord", name: "x", values: xs },
			y:
				ys.length > 1
					? { parameter: "y_coord", name: "y", values: ys }
					: null,
			columns: [],
			reference_truth_table: null,
			points,
			cancelled: false,
			duration_ms: 0,
			source_files: files.map((f) => f.name),
		},
		warnings,
	};
}

export function parseRunJson(content: string): RobustnessRun {
	const run = JSON.parse(content) as RobustnessRun;
	if (run.format !== ROBUSTNESS_RUN_FORMAT || !run.x || !run.points)
		throw new Error("Not a QCAForge robustness analysis file.");
	return run;
}

// ---------------------------------------------------------------------------
// Plot data
// ---------------------------------------------------------------------------

export interface AccuracyGrid {
	xs: number[];
	/** undefined for a one-parameter sweep */
	ys: number[] | undefined;
	/** values[iy][ix]; null where no (successful) result exists yet */
	values: (number | null)[][];
	points: (SweepPoint | undefined)[][];
}

/** What the plot shows: the run's own accuracy or that in one logic modality. */
export type PlotMetric = "accuracy" | LogicModality;

export function pointMetric(point: SweepPoint, metric: PlotMetric): number | null {
	if (metric === "accuracy") return point.accuracy;
	return point.modality_accuracy?.[metric] ?? null;
}

/** Logic modalities that points of the run were scored in. */
export function scoredModalities(run: RobustnessRun): LogicModality[] {
	const found = new Set<LogicModality>();
	for (const p of run.points)
		for (const m of Object.keys(p.modality_accuracy ?? {}))
			found.add(m as LogicModality);
	return (["binary", "ternary", "quaternary"] as LogicModality[]).filter((m) =>
		found.has(m),
	);
}

export function buildGrid(
	run: RobustnessRun,
	metric: PlotMetric = "accuracy",
): AccuracyGrid {
	const xs = run.x.values;
	const ys = run.y?.values;
	const rows = ys?.length ?? 1;
	const values: (number | null)[][] = Array.from({ length: rows }, () =>
		Array(xs.length).fill(null),
	);
	const points: (SweepPoint | undefined)[][] = Array.from(
		{ length: rows },
		() => Array(xs.length).fill(undefined),
	);
	for (const point of run.points) {
		if (point.iy >= rows || point.ix >= xs.length) continue;
		values[point.iy][point.ix] = pointMetric(point, metric);
		points[point.iy][point.ix] = point;
	}
	return { xs, ys, values, points };
}

export function summarizeRun(run: RobustnessRun, metric: PlotMetric = "accuracy") {
	const accuracies = run.points
		.map((p) => pointMetric(p, metric))
		.filter((a): a is number => a !== null);
	const failed = run.points.filter((p) => p.error).length;
	return {
		count: run.points.length,
		failed,
		invalid: run.points.filter((p) => p.invalid).length,
		sensitive: run.points.filter((p) => p.sensitivity?.sensitive).length,
		unconverged: run.points.filter(
			(p) => (p.unconverged_samples ?? 0) + (p.unconverged_substeps ?? 0) > 0,
		).length,
		fullyCorrect: accuracies.filter((a) => a >= 1 - 1e-9).length,
		mean: accuracies.length
			? accuracies.reduce((a, b) => a + b, 0) / accuracies.length
			: undefined,
		min: accuracies.length ? Math.min(...accuracies) : undefined,
	};
}

export interface CellCriticality {
	cell: DefectCellInfo;
	defects: number;
	failing: number;
	criticality: number;
	meanAccuracy: number;
	failingDefects: string[];
}

/**
 * Per-cell criticality of a defect enumeration or of a clock-zone
 * sensitivity sweep (mirrors qca_core's cell_criticality).
 */
export function cellCriticality(run: RobustnessRun): CellCriticality[] | undefined {
	const isCellAxis = (p?: string) => p === "defects.cell" || p === "zones.cell";
	const onX = isCellAxis(run.x.parameter);
	const onY = isCellAxis(run.y?.parameter);
	if (!onX && !onY) return undefined;
	const zones = (onX ? run.x.parameter : run.y?.parameter) === "zones.cell";
	const cells: DefectCellInfo[] | undefined = zones
		? run.zone_cells?.map(({ ordinal, index, label, position }) => ({
				ordinal,
				index,
				label,
				position,
			}))
		: run.defect_cells;
	if (!cells?.length) return undefined;
	const other = onX ? run.y : run.x;
	const result: CellCriticality[] = cells.map((cell) => ({
		cell,
		defects: 0,
		failing: 0,
		criticality: NaN,
		meanAccuracy: NaN,
		failingDefects: [],
	}));
	const sums = result.map(() => 0);
	for (const p of run.points) {
		const cellValue = onX ? p.x : (p.y ?? -1);
		const otherValue = onX ? p.y : p.x;
		if (cellValue < -0.5 || p.accuracy === null) continue;
		if (zones && other?.parameter === "zones.shift" && Math.round(otherValue ?? 0) === 0)
			continue;
		const i = Math.round(cellValue);
		const entry = result[i];
		if (!entry) continue;
		entry.defects++;
		sums[i] += p.accuracy;
		if (p.accuracy < 1 - 1e-9) {
			entry.failing++;
			let name = zones ? "clock zone moved" : "missing";
			if (zones && other?.parameter === "zones.shift" && otherValue !== null) {
				const shift = Math.round(otherValue);
				name = `clock zone ${shift > 0 ? "+" : ""}${shift}`;
			} else if (zones && other && otherValue !== null)
				name = `clock zone moved, ${other.parameter}=${otherValue}`;
			else if (other?.parameter === "defects.kind" && otherValue !== null)
				name = DEFECT_TYPE_NAMES[Math.round(otherValue)] ?? "?";
			else if (other?.parameter === "defects.cell2" && otherValue !== null && otherValue >= 0)
				name = `missing with cell ${Math.round(otherValue)}`;
			entry.failingDefects.push(name);
		}
	}
	result.forEach((entry, i) => {
		if (entry.defects > 0) {
			entry.meanAccuracy = sums[i] / entry.defects;
			entry.criticality = entry.failing / entry.defects;
		}
	});
	return result;
}

export interface AssignmentResult {
	assignment: ZoneAssignment;
	/** Absolute zones of the movable cells as digits. */
	code: string;
	points: number;
	correct: number;
	minAccuracy: number;
	unconvergedPoints: number;
	/** Fully correct at every value of the other axis. */
	passes: boolean;
}

/**
 * The assignments of a sweep over `zones.assignment` (mirrors qca_core's
 * assignment_results): passing ones first, then by moved cells and latency.
 */
export function assignmentResults(run: RobustnessRun): AssignmentResult[] | undefined {
	const isAxis = (p?: string) => !!p && (p === "zones.assignment" || p.startsWith("zones.assignment:"));
	const onX = isAxis(run.x.parameter);
	if ((!onX && !isAxis(run.y?.parameter)) || !run.zone_assignments?.length) return undefined;
	const results: AssignmentResult[] = run.zone_assignments.map((assignment) => ({
		assignment,
		code: assignment.absolute_zones.map((z) => z.toString(36)).join(""),
		points: 0,
		correct: 0,
		minAccuracy: Infinity,
		unconvergedPoints: 0,
		passes: false,
	}));
	for (const p of run.points) {
		const value = onX ? p.x : (p.y ?? -1);
		const entry = results[Math.max(0, Math.round(value))];
		if (!entry) continue;
		entry.points++;
		const accuracy = p.accuracy ?? 0;
		entry.minAccuracy = Math.min(entry.minAccuracy, accuracy);
		if (p.accuracy !== null && p.accuracy >= 1 - 1e-9) entry.correct++;
		if ((p.unconverged_samples ?? 0) + (p.unconverged_substeps ?? 0) > 0) entry.unconvergedPoints++;
	}
	return results
		.filter((r) => r.points > 0)
		.map((r) => ({ ...r, passes: r.correct === r.points }))
		.sort(
			(a, b) =>
				Number(b.passes) - Number(a.passes) ||
				a.assignment.changed - b.assignment.changed ||
				a.assignment.output_latency - b.assignment.output_latency ||
				b.minAccuracy - a.minAccuracy ||
				a.assignment.ordinal - b.assignment.ordinal,
		);
}

/** A copy of a design with the clock zones of an assignment. */
export function applyZoneAssignment<T extends { layers: { cells: { clock_phase_shift: number }[] }[] }>(
	design: T,
	cells: ZoneCellInfo[],
	assignment: ZoneAssignment,
): T {
	const copy = structuredClone(design);
	cells.forEach((cell, i) => {
		const target = copy.layers[cell.index.layer]?.cells[cell.index.cell];
		if (target) target.clock_phase_shift = 90 * (assignment.absolute_zones[i] % 4);
	});
	return copy;
}
