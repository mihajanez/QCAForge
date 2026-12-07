import { describe, expect, it } from "vitest";
import {
	allowedModalities,
	normalizeState,
	resolveModality,
	sameState,
	stateLetters,
} from "$lib/logic-modality";

describe("logic modality", () => {
	it("offers binary only for four-dot cells", () => {
		expect(allowedModalities(1).map((m) => m.id)).toEqual(["binary"]);
		expect(allowedModalities(2).map((m) => m.id)).toEqual([
			"binary",
			"ternary",
			"quaternary",
		]);
	});

	it("resolves designs without a modality", () => {
		expect(resolveModality(undefined, 1)).toBe("binary");
		expect(resolveModality(undefined, 2)).toBe("ternary");
		expect(resolveModality(undefined, 2, [[0, 3]])).toBe("quaternary");
		expect(resolveModality("quaternary", 1)).toBe("binary");
		expect(resolveModality("binary", 2)).toBe("binary");
	});

	it("reads states in the modality", () => {
		expect(stateLetters("ternary")).toEqual(["A", "B", "C"]);
		expect(normalizeState("ternary", "D")).toBe("C");
		expect(normalizeState("binary", "C")).toBeNull();
		expect(sameState("ternary", "C", "D")).toBe(true);
		expect(sameState("quaternary", "C", "D")).toBe(false);
		expect(sameState(undefined, "C", "D")).toBe(true);
	});
});
