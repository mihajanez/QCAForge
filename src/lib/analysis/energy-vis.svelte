<script lang="ts" module>
	export interface EnergyFlows {
		bath: number;
		clock: number;
		neighbours: number;
	}

	export interface EnergyCycle extends EnergyFlows {
		start: number;
		end: number;
	}

	export interface CellEnergy {
		index: { layer: number; cell: number };
		clock_zone: number;
		total: EnergyFlows;
		cycles: EnergyCycle[];
	}

	/** Energy report of a simulation (qca-core's QCAEnergyReport); meV, ps. */
	export interface EnergyReport {
		model: string;
		clock_period: number;
		duration: number;
		total: EnergyFlows;
		cycles: EnergyFlows[];
		average_per_cycle: EnergyFlows;
		cells: CellEnergy[];
	}

	export function loadEnergyReport(
		filename: string,
	): Promise<EnergyReport | null> {
		return invoke("load_energy_report", {
			filename,
		}) as Promise<EnergyReport | null>;
	}
</script>

<script lang="ts">
	import { invoke } from "@tauri-apps/api/core";
	import type { PanelInput, QCASimulation } from "$lib/qca-simulation";
	import { CellIndex } from "$lib/Cell";
	import BaseDataVis from "./base-data-vis.svelte";
	import * as Table from "$lib/components/ui/table/index.js";

	type Props = {
		qcaSimulation: QCASimulation | undefined;
		currentSample: number;
		title: string;
		inputs: PanelInput[];
		props: any;
	};

	let { qcaSimulation, title, inputs }: Props = $props();

	let report: EnergyReport | null | undefined = $state(undefined);
	let error: string | undefined = $state(undefined);
	let requestId = 0;

	$effect(() => {
		if (!qcaSimulation) return;
		const thisRequest = ++requestId;
		report = undefined;
		error = undefined;
		loadEnergyReport(qcaSimulation.filename)
			.then((result) => {
				if (thisRequest === requestId) report = result;
			})
			.catch((e) => {
				if (thisRequest === requestId) error = String(e);
			});
	});

	// Energies are reported in meV; QCADesigner-E and most of the literature
	// quote them in eV, so both are shown.
	function meV(value: number): string {
		if (value === 0) return "0";
		const abs = Math.abs(value);
		return abs >= 0.01 && abs < 1e4
			? value.toPrecision(3)
			: value.toExponential(2);
	}
	function eV(value: number): string {
		return (value / 1000).toExponential(2);
	}

	function cellLabel(cell: CellEnergy): string {
		const index = new CellIndex(cell.index.layer, cell.index.cell);
		const label = qcaSimulation?.getCell(index)?.label;
		return label ? `${label} (${index.toString()})` : index.toString();
	}

	// Cells by the energy they dissipated to the bath, largest first.
	function sortedCells(r: EnergyReport | null | undefined): CellEnergy[] {
		return r
			? [...r.cells].sort((a, b) => b.total.bath - a.total.bath)
			: [];
	}
	let cells: CellEnergy[] = $derived(sortedCells(report));
	let maxCellBath = $derived(
		cells.length > 0 ? Math.max(...cells.map((c) => c.total.bath), 0) : 0,
	);
</script>

<BaseDataVis {qcaSimulation} {title} {inputs} needDataLoad={false}>
	<div class="my-4 flex-1 min-h-0 overflow-auto pb-10 pr-2">
		{#if error}
			<div class="text-sm text-destructive">{error}</div>
		{:else if report === undefined}
			<div class="text-sm text-muted-foreground">Loading…</div>
		{:else if report === null}
			<div class="text-sm text-muted-foreground max-w-prose">
				This simulation has no energy report. The coherence vector model
				computes the energy that every cell dissipates to the thermal
				bath and exchanges with the clock and its neighbours; select it
				in the simulation settings to get one.
			</div>
		{:else}
			<div class="grid grid-cols-2 gap-3 lg:grid-cols-4 mb-6">
				<div class="rounded-md border p-3">
					<div class="text-xs text-muted-foreground">
						Dissipated per clock cycle
					</div>
					<div class="text-2xl font-semibold tabular-nums">
						{meV(report.average_per_cycle.bath)} meV
					</div>
					<div class="text-xs text-muted-foreground tabular-nums">
						{eV(report.average_per_cycle.bath)} eV, mean of {report
							.cycles.length} complete cycles
					</div>
				</div>
				<div class="rounded-md border p-3">
					<div class="text-xs text-muted-foreground">
						Dissipated in total
					</div>
					<div class="text-2xl font-semibold tabular-nums">
						{meV(report.total.bath)} meV
					</div>
					<div class="text-xs text-muted-foreground tabular-nums">
						{eV(report.total.bath)} eV in {report.duration.toFixed(
							1,
						)} ps
					</div>
				</div>
				<div class="rounded-md border p-3">
					<div class="text-xs text-muted-foreground">
						Mean dissipated power
					</div>
					<div class="text-2xl font-semibold tabular-nums">
						{report.duration > 0
							? (
									((report.total.bath * 1.602176634e-22) /
										(report.duration * 1e-12)) *
									1e9
								).toPrecision(3)
							: "–"} nW
					</div>
					<div class="text-xs text-muted-foreground tabular-nums">
						clock period {report.clock_period} ps
					</div>
				</div>
				<div class="rounded-md border p-3">
					<div class="text-xs text-muted-foreground">
						Simulated cells
					</div>
					<div class="text-2xl font-semibold tabular-nums">
						{report.cells.length}
					</div>
					<div class="text-xs text-muted-foreground">
						model: {report.model}
					</div>
				</div>
			</div>

			<h3 class="text-sm font-semibold mb-1">Per clock cycle</h3>
			<p class="text-xs text-muted-foreground mb-2 max-w-prose">
				Energy that leaves the cells, summed over the circuit: to the
				bath (dissipation), to the clock and to neighbouring cells
				(negative values: taken from them). Each cell's cycle starts
				when the clock of the next zone rises through the middle of its
				range; over a cycle that returns the cell to its initial state
				the three flows add up to zero.
			</p>
			<Table.Root class="mb-6">
				<Table.Header>
					<Table.Row>
						<Table.Head>Cycle</Table.Head>
						<Table.Head class="text-right">Bath [meV]</Table.Head>
						<Table.Head class="text-right">Clock [meV]</Table.Head>
						<Table.Head class="text-right"
							>Neighbours [meV]</Table.Head
						>
						<Table.Head class="text-right">Balance [meV]</Table.Head
						>
					</Table.Row>
				</Table.Header>
				<Table.Body>
					{#each report.cycles as cycle, k}
						<Table.Row>
							<Table.Cell>{k + 1}</Table.Cell>
							<Table.Cell class="text-right tabular-nums"
								>{meV(cycle.bath)}</Table.Cell
							>
							<Table.Cell class="text-right tabular-nums"
								>{meV(cycle.clock)}</Table.Cell
							>
							<Table.Cell class="text-right tabular-nums"
								>{meV(cycle.neighbours)}</Table.Cell
							>
							<Table.Cell
								class="text-right tabular-nums text-muted-foreground"
								>{meV(
									cycle.bath + cycle.clock + cycle.neighbours,
								)}</Table.Cell
							>
						</Table.Row>
					{/each}
				</Table.Body>
			</Table.Root>

			<h3 class="text-sm font-semibold mb-1">Per cell</h3>
			<p class="text-xs text-muted-foreground mb-2">
				Over the whole simulation, largest dissipation first.
			</p>
			<Table.Root>
				<Table.Header>
					<Table.Row>
						<Table.Head>Cell</Table.Head>
						<Table.Head>Zone</Table.Head>
						<Table.Head class="text-right">Bath [meV]</Table.Head>
						<Table.Head class="w-1/4"></Table.Head>
						<Table.Head class="text-right">Clock [meV]</Table.Head>
						<Table.Head class="text-right"
							>Neighbours [meV]</Table.Head
						>
					</Table.Row>
				</Table.Header>
				<Table.Body>
					{#each cells as cell}
						<Table.Row>
							<Table.Cell>{cellLabel(cell)}</Table.Cell>
							<Table.Cell>{cell.clock_zone}</Table.Cell>
							<Table.Cell class="text-right tabular-nums"
								>{meV(cell.total.bath)}</Table.Cell
							>
							<Table.Cell>
								<div
									class="h-2 rounded-r-sm bg-primary/70"
									style="width: {maxCellBath > 0
										? Math.max(
												0,
												(100 * cell.total.bath) /
													maxCellBath,
											)
										: 0}%"
								></div>
							</Table.Cell>
							<Table.Cell class="text-right tabular-nums"
								>{meV(cell.total.clock)}</Table.Cell
							>
							<Table.Cell class="text-right tabular-nums"
								>{meV(cell.total.neighbours)}</Table.Cell
							>
						</Table.Row>
					{/each}
				</Table.Body>
			</Table.Root>
		{/if}
	</div>
</BaseDataVis>
