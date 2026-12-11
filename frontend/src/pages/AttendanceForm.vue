<template>
  <PageHeader title="Crew attendance" back />
  <div class="flex-1 space-y-4 overflow-auto px-4 py-4">
    <FormControl v-model="doc.attendance_date" type="date" label="Date" />
    <FormControl v-model="doc.crew" type="select" label="Crew" :options="crewOptions" @update:model-value="fillWorkers" />
    <div v-for="row in doc.workers" :key="row.employee" class="flex items-center gap-2">
      <span class="flex-1 text-base text-ink-gray-8">{{ row.employee_name }}</span>
      <FormControl v-model="row.status" class="w-32" type="select" :options="statuses" />
    </div>
  </div>
  <SaveBar :error="error" @save="save" />
</template>

<script setup>
import { FormControl } from "frappe-ui";
import { computed, reactive, ref } from "vue";
import { useRouter } from "vue-router";

import PageHeader from "@/components/PageHeader.vue";
import SaveBar from "@/components/SaveBar.vue";
import { today } from "@/data/blocks";
import { queueChange, state } from "@/data/sync";

const statuses = ["Present", "Absent", "Half Day"];
const router = useRouter();
const error = ref("");
const doc = reactive({ attendance_date: today(), crew: "", workers: [] });

const crewOptions = computed(() => (state.masters?.crews || []).map((c) => ({ label: c.name, value: c.name })));

function fillWorkers(name) {
  const crew = (state.masters?.crews || []).find((c) => c.name === name);
  doc.workers = (crew?.members || []).map((m) => ({ ...m, status: "Present" }));
}

async function save() {
  if (!doc.crew || !doc.workers.length) return (error.value = "Choose a crew with members.");
  const workers = doc.workers.map(({ employee, status }) => ({ employee, status }));
  await queueChange("Crew Attendance", { ...doc, workers });
  router.push("/");
}
</script>
