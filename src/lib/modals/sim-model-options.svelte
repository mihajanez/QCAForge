<script lang="ts">
	import type { SimulationModel } from "$lib/SimulationModel";
	import BaseModal from "./base-modal.svelte";
	import { Input } from "$lib/components/ui/input";
	import { Label } from "$lib/components/ui/label";
	import { Button } from "$lib/components/ui/button";

	interface Props {
		isOpen: boolean;
		model: SimulationModel;
		applyCallback: () => void;
		/** Exports all model parameters for the QCASim analysis scripts. */
		onExport?: (model: SimulationModel) => void;
	}

	let {
		isOpen = $bindable(),
		model = $bindable(),
		applyCallback,
		onExport,
	}: Props = $props();

	// Export what is currently entered, even if not applied yet.
	function exportParameters(event: MouseEvent) {
		const form = (event.currentTarget as HTMLButtonElement).form;
		const data: any = form ? Object.fromEntries(new FormData(form)) : {};
		const settings = { ...model.model_settings };
		model.model_option_list.forEach((option: any) => {
			if (option.type !== "Input") return;
			if (option.descriptor.type === "NumberInput") {
				const value = parseFloat(data[option.unique_id]);
				if (!isNaN(value)) settings[option.unique_id] = value;
			} else if (option.descriptor.type === "BoolInput") {
				settings[option.unique_id] = option.unique_id in data;
			}
		});
		onExport?.({ ...model, model_settings: settings });
	}

	function applyModelChanges(data: any) {
		model.model_option_list.forEach((option: any) => {
			if (option.type !== "Input") return;

			if (option.descriptor.type === "NumberInput") {
				const value = parseFloat(data[option.unique_id]);
				if (!isNaN(value)) {
					model.model_settings[option.unique_id] = value;
				}
			} else if (option.descriptor.type === "BoolInput") {
				model.model_settings[option.unique_id] = option.unique_id in data;
			}
		});
		applyCallback();
	}
</script>

<BaseModal bind:open={isOpen} type="confirm" applyCallback={applyModelChanges}>
	{#snippet title()}
		{model.name} settings
	{/snippet}
	{#snippet description()}
		Configure parameters for the selected model.
	{/snippet}
	{#snippet footer()}
		{#if onExport}
			<Button
				type="button"
				variant="outline"
				class="sm:mr-auto"
				title="Export all model, clock generator and geometry parameters as JSON for the QCASim scripts"
				onclick={exportParameters}
			>
				Export parameters…
			</Button>
		{/if}
		<Button type="button" variant="secondary" onclick={() => (isOpen = false)}>
			Cancel
		</Button>
		<Button type="submit">Ok</Button>
	{/snippet}
	<div class="flex flex-col gap-2">
		{#each model.model_option_list as option}
			{#if option.type === "Header"}
				<p class="text-lg font-bold">{option.label}</p>
			{:else if option.type === "Break"}
				<hr />
			{:else if option.type === "Input"}
				{#if option.descriptor.type === "NumberInput" && option.descriptor.choices}
					<!-- A whole-number option that encodes a choice: value = index of the label -->
					<div class="flex flex-col gap-1.5">
						<Label for={option.unique_id}>{option.name}</Label>
						<select
							id={option.unique_id}
							name={option.unique_id}
							class="h-9 rounded-md border border-input bg-background px-3 py-1 text-sm"
							value={String(model.model_settings[option.unique_id] ?? 0)}
						>
							{#each option.descriptor.choices as label, index}
								<option value={String(index)}>{label}</option>
							{/each}
						</select>
					</div>
				{:else if option.descriptor.type === "NumberInput"}
					<div class="flex flex-col gap-1.5">
						<Label for={option.unique_id}>{option.name}</Label>
						<div class="flex items-center gap-2">
							<Input
								type="number"
								value={model.model_settings[option.unique_id]}
								name={option.unique_id}
								min={option.descriptor.min}
								max={option.descriptor.max}
								step={option.descriptor.whole_num ? "1" : "any"}
							/>
							{#if option.descriptor.unit}
								<span>{option.descriptor.unit}</span>
							{/if}
						</div>
					</div>
				{:else if option.descriptor.type === "BoolInput"}
					<div class="flex items-center gap-2" title={option.description}>
						<input
							type="checkbox"
							id={option.unique_id}
							name={option.unique_id}
							class="size-4 accent-primary"
							checked={Boolean(model.model_settings[option.unique_id])}
						/>
						<Label for={option.unique_id}>{option.name}</Label>
					</div>
				{/if}
			{/if}
		{/each}
	</div>
</BaseModal>
