<script lang="ts">
	import "../../app.css";
	import { Toaster } from "$lib/components/ui/sonner";
	import { ModeWatcher } from "mode-watcher";
	import { onMount, onDestroy } from "svelte";

	import { page } from "$app/state";
	import { emit, listen } from "@tauri-apps/api/event";
	import {
		EVENT_NEW_FILE,
		EVENT_OPEN_DESIGN,
		EVENT_OPEN_DESIGN_FILE,
		EVENT_OPEN_SIMULATION,
		EVENT_OPEN_SIMULATION_FILE,
		EVENT_SAVE_FILE,
		EVENT_SAVE_FILE_AS,
		EVENT_EXPORT_FIGURE,
	} from "$lib/utils/events";
	import { goto } from "$app/navigation";
	import { open } from "@tauri-apps/plugin-dialog";
	import {
		design,
		design_filename,
		design_import_filename,
		recentFilesManager,
		simulation,
		simulation_filename,
	} from "$lib/globals";
	import {
		createDefaultQCADesignFile,
		DESIGN_OPEN_FILTERS,
		isQCADesignerFile,
		readDesignFile,
		type NewDesignConfig,
	} from "$lib/qca-design";
	import { toast } from "svelte-sonner";
	import { get } from "svelte/store";
	import { basename } from "@tauri-apps/api/path";
	import { getCurrentWebviewWindow } from "@tauri-apps/api/webviewWindow";
	import { loadSimulationFromFile } from "$lib/qca-simulation";
	import Sidebar from "$lib/components/sidebar.svelte";
	import NewDesignSetup from "$lib/modals/new-design-setup.svelte";
	import { lastDirectoryManager } from "$lib/last-directory";
	import DesignPage from "$lib/design/design-page.svelte";
	import AnalysisPage from "$lib/analysis/analysis-page.svelte";
	import RobustnessPage from "$lib/robustness/robustness-page.svelte";

	let { children } = $props();
	const appWindow = getCurrentWebviewWindow();

	let isNewDesignOpen: boolean = $state(false);

	// The design/analysis views are mounted here (once a design/simulation first
	// exists) rather than by the /design and /analysis routes themselves, and kept
	// alive - only their visibility toggles with the route - so that switching
	// between them never tears down and rebuilds camera position, selection, and
	// panel state.
	let isDesignRoute = $derived(page.url.pathname.startsWith("/design"));
	let isAnalysisRoute = $derived(page.url.pathname.startsWith("/analysis"));
	let isRobustnessRoute = $derived(
		page.url.pathname.startsWith("/robustness"),
	);
	// Mounted on first visit, then kept alive like the other views.
	let robustnessVisited = $state(false);
	$effect(() => {
		if (isRobustnessRoute) robustnessVisited = true;
	});

	function setDesignTitle(value: string | undefined, imported: boolean) {
		if (value) {
			basename(value).then((name) =>
				appWindow.setTitle(
					`QCAForge - ${name}${imported ? " (imported, not saved)" : ""}`,
				),
			);
			recentFilesManager.fileOpened(value);
		} else appWindow.setTitle(`QCAForge`);
	}

	design_filename.subscribe((value) => {
		if (value) setDesignTitle(value, false);
		else setDesignTitle(get(design_import_filename), true);
	});
	simulation_filename.subscribe((value) => {
		const ANALYSIS_MODE = page.url.pathname.startsWith("/analysis");
		if (value) {
			basename(value).then((name) =>
				appWindow.setTitle(`QCAForge - ${name}`),
			);
			recentFilesManager.fileOpened(value);
		} else appWindow.setTitle(`QCAForge`);
	});

	function onCreateNewDesign(newDesignConfig: NewDesignConfig) {
		createDefaultQCADesignFile(newDesignConfig).then((qcaDesignFile) => {
			design.set(qcaDesignFile);
			design_import_filename.set(undefined);
			design_filename.set(undefined);
			goto(`/design`);
		});
	}

	listen(EVENT_NEW_FILE, () => {
		isNewDesignOpen = true;
	});

	/**
	 * Opens a QCAForge (.qcd) or QCADesigner (.qca) design. A QCADesigner
	 * design is converted: it opens without a file name, so that saving
	 * asks where to store it as a .qcd file (or as .qca again).
	 */
	function openDesign(filename: string) {
		readDesignFile(filename)
			.then(({ designFile, warnings }) => {
				const imported = isQCADesignerFile(filename);
				design_import_filename.set(imported ? filename : undefined);
				design_filename.set(imported ? undefined : filename);
				setDesignTitle(filename, imported);
				design.set(designFile);
				lastDirectoryManager.setDirectoryFromFilePath("design", filename);
				if (imported)
					basename(filename).then((name) =>
						toast.success(`Imported QCADesigner design ${name}`, {
							description: ["Binary logic.", ...warnings].join(" "),
							duration: 8000,
						}),
					);
				goto(`/design`);
			})
			.catch((error) => {
				console.error("Failed to load design file:", filename, error);
				toast.error(`Could not open the design: ${error}`);
			});
	}

	listen(EVENT_OPEN_DESIGN, () => {
		lastDirectoryManager.getDirectory("design").then((defaultPath) => {
			open({
				title: "Load design",
				filters: DESIGN_OPEN_FILTERS,
				defaultPath,
			}).then((filename) => {
				if (!filename) return;
				openDesign(filename as string);
			});
		});
	});
	listen(EVENT_OPEN_SIMULATION, () => {
		lastDirectoryManager.getDirectory("simulation").then((defaultPath) => {
			open({
				title: "Load simulation",
				filters: [{ name: "Simulation", extensions: ["qcs"] }],
				defaultPath,
			}).then((filename) => {
				if (!filename) return;
				loadSimulationFromFile(filename)
					.then((qcaSimulation) => {
						simulation_filename.set(filename);
						simulation.set(qcaSimulation);
						lastDirectoryManager.setDirectoryFromFilePath(
							"simulation",
							filename,
						);
						goto("/analysis");
					})
					.catch((err) => {
						console.error(err);
					});
			});
		});
	});

	listen(EVENT_OPEN_DESIGN_FILE, (event) => {
		openDesign(event.payload as string);
	});

	listen(EVENT_OPEN_SIMULATION_FILE, (event) => {
		const filename = event.payload as string;
		loadSimulationFromFile(filename as string)
			.then((qcaSimulation) => {
				simulation_filename.set(filename);
				simulation.set(qcaSimulation);
				lastDirectoryManager.setDirectoryFromFilePath(
					"simulation",
					filename,
				);
				goto("/analysis");
			})
			.catch((err) => {
				console.error(err);
			});
	});

	// Native menu accelerators don't reliably fire while the webview has focus (a Tauri/WebView2 issue), so mirror window_menu.rs's shortcuts here.
	const MENU_SHORTCUTS: { key: string; shift?: boolean; event: string }[] = [
		{ key: "n", event: EVENT_NEW_FILE },
		{ key: "o", event: EVENT_OPEN_DESIGN },
		{ key: "s", event: EVENT_SAVE_FILE },
		{ key: "s", shift: true, event: EVENT_SAVE_FILE_AS },
		{ key: "e", event: EVENT_EXPORT_FIGURE },
	];

	function handleMenuShortcut(e: KeyboardEvent) {
		if (!(e.ctrlKey || e.metaKey) || e.repeat) return;
		const key = e.key.toLowerCase();
		const match = MENU_SHORTCUTS.find(
			(s) => s.key === key && !!s.shift === e.shiftKey,
		);
		if (!match) return;
		e.preventDefault();
		emit(match.event);
	}

	onMount(() => {
		window.addEventListener("keydown", handleMenuShortcut);
	});

	onDestroy(() => {
		window.removeEventListener("keydown", handleMenuShortcut);
	});
</script>

<Toaster />

<div class="flex flex-row h-full">
	<Sidebar />

	<div class="flex h-full w-full overflow-auto">
		{@render children()}

		{#if $design}
			<div
				class="h-full w-full flex flex-col"
				style:display={isDesignRoute ? "flex" : "none"}
			>
				<DesignPage />
			</div>
		{/if}

		{#if $simulation}
			<div
				class="h-full w-full flex flex-col"
				style:display={isAnalysisRoute ? "flex" : "none"}
			>
				<AnalysisPage />
			</div>
		{/if}

		{#if robustnessVisited}
			<div
				class="h-full w-full flex flex-col"
				style:display={isRobustnessRoute ? "flex" : "none"}
			>
				<RobustnessPage active={isRobustnessRoute} />
			</div>
		{/if}
	</div>
</div>

<ModeWatcher />
<Toaster />
<NewDesignSetup bind:isOpen={isNewDesignOpen} {onCreateNewDesign} />
