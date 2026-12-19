import { invoke } from "@tauri-apps/api/core";
import { basename, join } from "@tauri-apps/api/path";
import { save } from "@tauri-apps/plugin-dialog";
import { writeTextFile } from "@tauri-apps/plugin-fs";
import { getDotRadius, type CellArchitecture } from "./CellArchitecture";
import type { Layer } from "./Layer";
import type { SimulationModel } from "./SimulationModel";
import { lastDirectoryManager } from "./last-directory";

export const MODEL_PARAMETERS_FORMAT = "qcaforge-model-parameters";
export const MODEL_PARAMETERS_FORMAT_VERSION = 1;

export type ParameterGroup = "geometry" | "model" | "clock" | "defects" | "zones";

/**
 * A numeric design or simulation parameter. `id` is shared with the
 * robustness analysis backend and QCASim's `scripts/model_params.py`:
 * `geometry.cell_size`, `geometry.dot_radius`, `geometry.dot_diameter`,
 * `geometry.layer_z:<layer>`, `geometry.cell_offset_x:<label>`,
 * `geometry.cell_offset_y:<label>`, `model.<key>`, `clock.<key>` and the
 * random defects of a Monte Carlo study, `defects.displacement`,
 * `defects.rotation`, `defects.missing` and `defects.seed`.
 */
export interface ParameterDescriptor {
	id: string;
	group: ParameterGroup;
	key: string;
	name: string;
	description?: string;
	unit?: string;
	min?: number;
	max?: number;
	whole_num: boolean;
	value: number;
}

export const PARAMETER_GROUP_NAMES: Record<ParameterGroup, string> = {
	geometry: "Geometry",
	model: "Model settings",
	clock: "Clock generator settings",
	defects: "Defects (Monte Carlo and enumeration)",
	zones: "Clock zones",
};

/**
 * Clock-zone parameters (QCACore 1.6): `zones.cell` moves one normal or
 * output cell (0..N-1 in signal order; -1 none) by `zones.shift` quarter
 * periods; `zones.assignment` selects one of the layout's causal clock-zone
 * assignments (0 = the original).
 */
export function zoneParameters(cells: number, assignments: number): ParameterDescriptor[] {
	if (cells === 0) return [];
	return [
		{
			id: "zones.cell",
			group: "zones",
			key: "cell",
			name: "Cell moved to another clock zone",
			description:
				"Number of a normal or output cell (0..N-1 in signal order from the inputs; -1 none) that zones.shift moves; sweep it over every cell, with zones.shift over -1 and 1, for a clock-zone sensitivity map.",
			min: -1,
			max: cells - 1,
			whole_num: true,
			value: -1,
		},
		{
			id: "zones.shift",
			group: "zones",
			key: "shift",
			name: "Clock-zone shift of the moved cell",
			description: "Quarter periods by which zones.cell moves (positive: later).",
			min: -3,
			max: 3,
			whole_num: true,
			value: 0,
		},
		{
			id: "zones.assignment",
			group: "zones",
			key: "assignment",
			name: "Clock-zone assignment",
			description:
				"One of the causal clock-zone assignments of the layout (zones counted along the signal path, at most one quarter period per cell; 0 = the original); sweep it over all of them with the cell update order as the second parameter to find the assignments that work in every order.",
			min: 0,
			max: Math.max(0, assignments - 1),
			whole_num: true,
			value: 0,
		},
	];
}

/**
 * Random fabrication defects of the normal and output cells. Sweeping
 * `defects.seed` over 0..N-1 (usually as the second axis) simulates N Monte
 * Carlo samples of every defect level; each sample keeps its pattern of
 * defects when their size is swept.
 */
export function defectParameters(): ParameterDescriptor[] {
	return [
		{
			id: "defects.displacement",
			group: "defects",
			key: "displacement",
			name: "Random cell displacement (standard deviation)",
			description:
				"Every normal and output cell is displaced by a Gaussian random amount in x and in y.",
			unit: "nm",
			min: 0,
			whole_num: false,
			value: 0,
		},
		{
			id: "defects.rotation",
			group: "defects",
			key: "rotation",
			name: "Random cell rotation (standard deviation)",
			description:
				"Every normal and output cell is rotated by a Gaussian random angle.",
			unit: "°",
			min: 0,
			whole_num: false,
			value: 0,
		},
		{
			id: "defects.missing",
			group: "defects",
			key: "missing",
			name: "Probability of a missing cell",
			description: "Every normal cell is left out with this probability.",
			min: 0,
			max: 1,
			whole_num: false,
			value: 0,
		},
		{
			id: "defects.seed",
			group: "defects",
			key: "seed",
			name: "Monte Carlo sample",
			description:
				"Index of the random sample; sweep it over 0..N-1 for N samples per defect level.",
			min: 0,
			whole_num: true,
			value: 0,
		},
		{
			id: "defects.cell",
			group: "defects",
			key: "cell",
			name: "Defective cell (enumeration)",
			description:
				"Number of a normal cell (0..N-1 in layer and cell order; -1 none) that is made defective as defects.kind says; sweep it over every cell for a criticality map.",
			min: -1,
			whole_num: true,
			value: -1,
		},
		{
			id: "defects.kind",
			group: "defects",
			key: "kind",
			name: "Defect of the defective cell",
			description: "0 missing, 1 to 4 stuck at A, B, C or D.",
			min: 0,
			max: 4,
			whole_num: true,
			value: 0,
		},
		{
			id: "defects.cell2",
			group: "defects",
			key: "cell2",
			name: "Second missing cell (enumeration)",
			description:
				"Number of a second normal cell that is missing (-1 none), for double defects.",
			min: -1,
			whole_num: true,
			value: -1,
		},
		{
			id: "defects.mask",
			group: "defects",
			key: "mask",
			name: "Missing cells (bit mask, enumeration)",
			description:
				"Bit k set: normal cell k (as in defects.cell) is missing; sweep it over 0..2^N-1 for every deletion pattern of N cells.",
			min: 0,
			whole_num: true,
			value: 0,
		},
	];
}

function optionParameters(
	group: "model" | "clock",
	optionList: any[] | undefined,
	settings: any,
	defaults: any,
): ParameterDescriptor[] {
	return (optionList ?? [])
		.filter(
			(option) =>
				option.type === "Input" &&
				option.descriptor?.type === "NumberInput",
		)
		.map((option) => ({
			id: `${group}.${option.unique_id}`,
			group,
			key: option.unique_id,
			name: option.name,
			description: option.description || undefined,
			unit: option.descriptor.unit ?? undefined,
			min: option.descriptor.min ?? undefined,
			max: option.descriptor.max ?? undefined,
			whole_num: !!option.descriptor.whole_num,
			value: Number(
				settings?.[option.unique_id] ?? defaults?.[option.unique_id],
			),
		}));
}

/**
 * Every numeric parameter of a design and its simulation model: cell
 * geometry, model settings and clock generator settings.
 */
export function collectParameters(
	layers: Layer[],
	cellArchitectures: Map<string, CellArchitecture>,
	model: SimulationModel | undefined,
	modelSettings: any = model?.model_settings,
	clockSettings: any = model?.clock_generator_settings,
): ParameterDescriptor[] {
	const parameters: ParameterDescriptor[] = [];
	const architecture = layers.length
		? cellArchitectures.get(layers[0].cell_architecture_id)
		: undefined;

	if (architecture) {
		parameters.push(
			{
				id: "geometry.cell_size",
				group: "geometry",
				key: "cell_size",
				name: "Cell size (intercell distance)",
				description:
					"Side length of a cell; cell positions are scaled with it.",
				unit: "nm",
				min: 0,
				whole_num: false,
				value: architecture.side_length,
			},
			{
				id: "geometry.dot_radius",
				group: "geometry",
				key: "dot_radius",
				name: "Quantum dot placement radius",
				description:
					"Distance of the quantum dots from the cell center.",
				unit: "nm",
				min: 0,
				whole_num: false,
				value: getDotRadius(architecture),
			},
			{
				id: "geometry.dot_diameter",
				group: "geometry",
				key: "dot_diameter",
				name: "Quantum dot diameter",
				unit: "nm",
				min: 0,
				whole_num: false,
				value: architecture.dot_diameter,
			},
		);
	}

	layers.forEach((layer, i) => {
		parameters.push({
			id: `geometry.layer_z:${i}`,
			group: "geometry",
			key: `layer_z:${i}`,
			name: `Layer "${layer.name}" z-position`,
			unit: "nm",
			whole_num: false,
			value: layer.z_position,
		});
	});

	const labels = [
		...new Set(
			layers.flatMap((layer) =>
				layer.cells
					.map((cell) => cell.label)
					.filter((label): label is string => !!label),
			),
		),
	];
	for (const label of labels) {
		for (const axis of ["x", "y"]) {
			parameters.push({
				id: `geometry.cell_offset_${axis}:${label}`,
				group: "geometry",
				key: `cell_offset_${axis}:${label}`,
				name: `Cell "${label}" ${axis}-offset`,
				description: `Displacement of the cell labelled "${label}" along ${axis} from its designed position.`,
				unit: "nm",
				whole_num: false,
				value: 0,
			});
		}
	}

	if (model) {
		parameters.push(
			...optionParameters(
				"model",
				model.model_option_list,
				modelSettings,
				model.model_settings,
			),
			...optionParameters(
				"clock",
				model.clock_generator_option_list,
				clockSettings,
				model.clock_generator_settings,
			),
		);
	}
	return parameters;
}

export function formatParameterLabel(parameter: {
	name: string;
	unit?: string;
}): string {
	return parameter.unit
		? `${parameter.name} (${parameter.unit})`
		: parameter.name;
}

/**
 * Exports all parameters of the selected model (plus the design geometry
 * they act on) as JSON for QCASim's analysis scripts.
 */
export function buildModelParametersExport(
	layers: Layer[],
	cellArchitectures: Map<string, CellArchitecture>,
	model: SimulationModel,
	qcaCoreVersion: string,
	designFile: string | undefined,
) {
	const usedArchitectureIds = [
		...new Set(layers.map((layer) => layer.cell_architecture_id)),
	];
	return {
		format: MODEL_PARAMETERS_FORMAT,
		version: MODEL_PARAMETERS_FORMAT_VERSION,
		exported_at: new Date().toISOString(),
		qca_core_version: qcaCoreVersion,
		design_file: designFile ?? null,
		model: { id: model.id, name: model.name },
		parameters: collectParameters(layers, cellArchitectures, model),
		model_settings: model.model_settings,
		clock_generator_settings: model.clock_generator_settings,
		cell_architectures: Object.fromEntries(
			usedArchitectureIds
				.filter((id) => cellArchitectures.has(id))
				.map((id) => [id, cellArchitectures.get(id)]),
		),
	};
}

export async function exportModelParameters(
	layers: Layer[],
	cellArchitectures: Map<string, CellArchitecture>,
	model: SimulationModel,
	designFile: string | undefined,
): Promise<string | undefined> {
	const designName = designFile
		? (await basename(designFile)).replace(/\.[^./\\]+$/, "")
		: "design";
	const defaultName = `${designName}_${model.id}_parameters.json`;
	const dir = await lastDirectoryManager.getDirectory("design");
	const filename = await save({
		defaultPath: dir ? await join(dir, defaultName) : defaultName,
		title: "Export model parameters",
		filters: [{ name: "JSON", extensions: ["json"] }],
	});
	if (!filename) return undefined;

	const qcaCoreVersion = (await invoke("get_sim_version")) as string;
	const content = buildModelParametersExport(
		layers,
		cellArchitectures,
		model,
		qcaCoreVersion,
		designFile,
	);
	await writeTextFile(filename, JSON.stringify(content, null, 2));
	return filename;
}
