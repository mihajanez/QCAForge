/**
 * Logic modality of a design (mirrors qca-core's `LogicModality`).
 *
 * A four-dot cell has two states, A (P = -1) and B (P = +1). An eight-dot
 * cell has four: A and B on its first polarization, C (P2 = +1) and D
 * (P2 = -1) on its second. The modality decides how they are used:
 *
 * - binary: only A and B are logic values,
 * - ternary: C and D are the same third value (logic 0),
 * - quaternary: C and D are two distinct values.
 */

import type { CellArchitecture } from "./CellArchitecture";
import type { Layer } from "./Layer";

export type LogicModality = "binary" | "ternary" | "quaternary";

export const STATE_LETTERS = ["A", "B", "C", "D"];

export interface LogicModalityInfo {
	id: LogicModality;
	name: string;
	description: string;
	numStates: number;
	/** Polarization components a cell needs (1 = four-dot, 2 = eight-dot). */
	minPolarizationCount: number;
}

export const LOGIC_MODALITIES: LogicModalityInfo[] = [
	{
		id: "binary",
		name: "Binary",
		description: "Two values, A and B.",
		numStates: 2,
		minPolarizationCount: 1,
	},
	{
		id: "ternary",
		name: "Ternary",
		description:
			"Three values, A, B and C; D is read as C (both are logic 0).",
		numStates: 3,
		minPolarizationCount: 2,
	},
	{
		id: "quaternary",
		name: "Quaternary",
		description:
			"Four values, A, B, C and D; the two zero states are kept apart.",
		numStates: 4,
		minPolarizationCount: 2,
	},
];

export function getLogicModalityInfo(id: LogicModality): LogicModalityInfo {
	return LOGIC_MODALITIES.find((m) => m.id === id) ?? LOGIC_MODALITIES[0];
}

export function numStates(modality: LogicModality): number {
	return getLogicModalityInfo(modality).numStates;
}

export function stateLetters(modality: LogicModality): string[] {
	return STATE_LETTERS.slice(0, numStates(modality));
}

/** Polarization components of the cells of the first layer (1 or 2). */
export function polarizationCount(
	layers: Layer[],
	cell_architectures: Map<string, CellArchitecture>,
): number {
	const architecture = layers[0]
		? cell_architectures.get(layers[0].cell_architecture_id)
		: undefined;
	return architecture
		? Math.max(1, Math.floor(architecture.dot_count / 4))
		: 1;
}

/** Modalities cells with `count` polarization components can carry. */
export function allowedModalities(count: number): LogicModalityInfo[] {
	return LOGIC_MODALITIES.filter((m) => m.minPolarizationCount <= count);
}

/** Smallest polarization count over every layer (the modality must fit all). */
export function minPolarizationCount(
	layers: Layer[],
	cell_architectures: Map<string, CellArchitecture>,
): number {
	let count = Infinity;
	for (const layer of layers) {
		const architecture = cell_architectures.get(layer.cell_architecture_id);
		if (architecture)
			count = Math.min(
				count,
				Math.max(1, Math.floor(architecture.dot_count / 4)),
			);
	}
	return Number.isFinite(count) ? count : 1;
}

export function defaultModality(count: number): LogicModality {
	return count >= 2 ? "ternary" : "binary";
}

/**
 * Modality of a design: the one it selects, or - for designs saved before
 * the setting existed - binary for four-dot cells, and for eight-dot cells
 * quaternary if its custom input sequence uses D, otherwise ternary.
 */
export function resolveModality(
	selected: LogicModality | undefined | null,
	count: number,
	customInputSequence: number[][] = [],
): LogicModality {
	const allowed = allowedModalities(count).map((m) => m.id);
	if (selected && allowed.includes(selected)) return selected;
	if (count < 2) return "binary";
	return customInputSequence.some((vector) => vector.some((s) => s >= 3))
		? "quaternary"
		: "ternary";
}

/** Reads a simulated state in the given modality (ternary: D is C, binary: C and D are no value). */
export function normalizeState(
	modality: LogicModality | undefined,
	value: string | null,
): string | null {
	if (value === null) return null;
	if (modality === "ternary" && value === "D") return "C";
	if (modality === "binary" && (value === "C" || value === "D")) return null;
	return value;
}

export function sameState(
	modality: LogicModality | undefined,
	a: string | null,
	b: string | null,
): boolean {
	// Runs made before modalities existed are ternary/binary: C and D alike.
	const m = modality ?? "ternary";
	const x = normalizeState(m, a);
	const y = normalizeState(m, b);
	return x !== null && y !== null && x === y;
}
