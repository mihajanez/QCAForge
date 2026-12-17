<script lang="ts">
	import { emit } from "@tauri-apps/api/event";
	import { revealItemInDir } from "@tauri-apps/plugin-opener";
	import Icon from "@iconify/svelte";
	import { Button } from "$lib/components/ui/button";
	import * as Table from "$lib/components/ui/table/index.js";
	import { EVENT_OPEN_SIMULATION_FILE } from "$lib/utils/events";
	import {
		formatAxisLabel,
		formatNumber,
		type RobustnessRun,
		type SweepPoint,
	} from "./robustness";
	import { sameState as sameLogicState } from "$lib/logic-modality";

	interface Props {
		run: RobustnessRun;
		point: SweepPoint | undefined;
	}

	let { run, point }: Props = $props();

	const isReference = $derived(run.expected_behavior === "reference");

	// In the run's logic modality (ternary: C and D are the same value, as in
	// analyze_truth.py's _equivariance; quaternary: they differ).
	function sameState(a: string | null, b: string | null): boolean {
		return sameLogicState(run.logic_modality, a, b);
	}

	function expectedValue(row: number, column: number): string | null | undefined {
		if (!isReference || !run.columns[column]?.is_output) return undefined;
		return run.reference_truth_table?.rows[row]?.[column];
	}
</script>

{#if !point}
	<p class="text-sm text-muted-foreground">
		Click a point in the plot to inspect its truth table.
	</p>
{:else}
	<div class="flex flex-col gap-3 text-sm">
		<dl class="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1">
			<dt class="text-muted-foreground">{formatAxisLabel(run.x)}</dt>
			<dd>{formatNumber(point.x)}</dd>
			{#if run.y && point.y !== null}
				<dt class="text-muted-foreground">{formatAxisLabel(run.y)}</dt>
				<dd>{formatNumber(point.y)}</dd>
			{/if}
			<dt class="text-muted-foreground">Accuracy</dt>
			<dd class="font-semibold">
				{point.accuracy === null
					? "–"
					: `${(point.accuracy * 100).toFixed(1)} %`}
			</dd>
			{#each Object.entries(point.modality_accuracy ?? {}) as [modality, value]}
				<dt class="text-muted-foreground capitalize">{modality} rows</dt>
				<dd>{(value * 100).toFixed(1)} %</dd>
			{/each}
			{#if point.margins}
				<dt class="text-muted-foreground" title="How far the output polarization exceeds what a value needs (negative: an output cannot be read)">Polarization margin</dt>
				<dd>min {point.margins.polarization_min.toFixed(3)}, mean {point.margins.polarization_mean.toFixed(3)}</dd>
				{#if point.margins.energy_min !== null && point.margins.energy_min !== undefined}
					<dt class="text-muted-foreground" title="How far the lowest charge configuration of another logic state lies above that of the output's state, in the field of its neighbours">Energy margin</dt>
					<dd>min {point.margins.energy_min.toPrecision(3)} meV, mean {point.margins.energy_mean?.toPrecision(3)} meV</dd>
				{/if}
			{/if}
			{#if (point.unconverged_samples ?? 0) > 0 || (point.unconverged_substeps ?? 0) > 0}
				<dt class="text-muted-foreground">Unconverged</dt>
				<dd class="text-destructive">
					{point.unconverged_samples ?? 0} samples, {point.unconverged_substeps ?? 0} sub-steps
				</dd>
			{/if}
			{#if point.duration_ms > 0}
				<dt class="text-muted-foreground">Simulation time</dt>
				<dd>{(point.duration_ms / 1000).toFixed(2)} s</dd>
			{/if}
		</dl>

		{#if point.invalid}
			<p class="rounded-md border p-2 text-muted-foreground">
				Not simulated: {point.invalid}
			</p>
		{/if}

		{#if point.sensitivity}
			<div class="rounded-md border p-2 {point.sensitivity.sensitive ? 'border-destructive' : ''}">
				<p class={point.sensitivity.sensitive ? "font-medium text-destructive" : "font-medium"}>
					{point.sensitivity.sensitive
						? "Numerically sensitive: the outputs change"
						: "Not numerically sensitive"}
				</p>
				<ul class="text-xs text-muted-foreground">
					{#each point.sensitivity.checks as check}
						<li>
							{check.setting}:
							{check.error
								? check.error
								: `${check.differing_rows} row${check.differing_rows === 1 ? "" : "s"} differ`}
							{#if check.unconverged > 0}({check.unconverged} unconverged){/if}
						</li>
					{/each}
				</ul>
			</div>
		{/if}

		{#if point.error}
			<p class="rounded-md border border-destructive p-2 text-destructive">
				{point.error}
			</p>
		{/if}

		{#if point.simulation_file}
			<div class="flex flex-wrap gap-2">
				<Button
					size="sm"
					variant="secondary"
					onclick={() =>
						emit(EVENT_OPEN_SIMULATION_FILE, point.simulation_file)}
				>
					<Icon icon="material-symbols:search-insights-rounded" />
					Open simulation
				</Button>
				<Button
					size="sm"
					variant="ghost"
					onclick={() => revealItemInDir(point.simulation_file!)}
				>
					<Icon icon="material-symbols:folder-open-outline" />
					Show in folder
				</Button>
			</div>
		{/if}

		{#if point.truth_table && run.columns.length > 0}
			<div class="overflow-auto">
				<Table.Root>
					<Table.Header>
						<Table.Row>
							<Table.Head>#</Table.Head>
							{#each run.columns as column}
								<Table.Head
									title={column.is_output ? "Output" : "Input"}
								>
									{column.label}
									<span class="text-xs text-muted-foreground">
										{column.is_output ? "out" : "in"}
									</span>
								</Table.Head>
							{/each}
							<Table.Head>Score</Table.Head>
						</Table.Row>
					</Table.Header>
					<Table.Body>
						{#each point.truth_table.rows as row, r}
							{@const score = point.row_accuracy[r]}
							<Table.Row
								class={score !== undefined && score < 1
									? "bg-destructive/10"
									: ""}
							>
								<Table.Cell>{r}</Table.Cell>
								{#each row as value, c}
									{@const expected = expectedValue(r, c)}
									{@const mismatch =
										expected !== undefined &&
										expected !== null &&
										!sameState(expected, value)}
									<Table.Cell
										class={mismatch
											? "font-semibold text-destructive"
											: ""}
										title={mismatch
											? `Nominal design: ${expected}`
											: undefined}
									>
										{value ?? "NaN"}{#if mismatch}
											<span class="text-xs"> ≠{expected}</span>
										{/if}
									</Table.Cell>
								{/each}
								<Table.Cell>
									{score === undefined ? "" : score.toFixed(2)}
								</Table.Cell>
							</Table.Row>
						{/each}
					</Table.Body>
				</Table.Root>
			</div>
		{/if}
	</div>
{/if}
