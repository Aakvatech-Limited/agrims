import { computed } from "vue";

import { state } from "./sync";

export const blockOptions = computed(() =>
  (state.masters?.blocks || []).map((b) => ({ label: `${b.name} · ${b.crop || ""}`, value: b.name })),
);

export const findBlock = (name) => (state.masters?.blocks || []).find((b) => b.name === name);
export const findCrop = (name) => (state.masters?.crops || []).find((c) => c.name === name);

export const today = () => new Date().toISOString().slice(0, 10);
