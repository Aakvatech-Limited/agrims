<template>
  <PageHeader title="Field work" back />
  <div class="flex-1 space-y-4 overflow-auto px-4 py-4">
    <FormControl v-model="doc.work_date" type="date" label="Date" />
    <FormControl v-model="doc.block" type="select" label="Block" :options="blockOptions" />
    <FormControl v-model="doc.field_activity" type="select" label="Activity" :options="activityOptions" />
    <FormControl v-model="doc.quantity" type="number" label="Quantity" />
    <FormControl v-model="doc.area" type="number" label="Area (ha)" />
    <WorkerLines v-model="doc.workers" quantity />
  </div>
  <SaveBar :error="error" @save="save" />
</template>

<script setup>
import { FormControl } from "frappe-ui";
import { computed, reactive, ref } from "vue";
import { useRouter } from "vue-router";

import PageHeader from "@/components/PageHeader.vue";
import SaveBar from "@/components/SaveBar.vue";
import WorkerLines from "@/components/WorkerLines.vue";
import { blockOptions, findBlock, today } from "@/data/blocks";
import { getLocation } from "@/data/location";
import { queueChange, state } from "@/data/sync";

const router = useRouter();
const error = ref("");
const doc = reactive({ work_date: today(), block: "", field_activity: "", quantity: null, area: null, workers: [] });

const activityOptions = computed(() => {
  const block = findBlock(doc.block);
  return (state.masters?.field_activities || [])
    .filter(
      (a) =>
        !block ||
        !a.crops.length ||
        a.crops.some((c) => c.crop === block.crop && (!c.crop_stage || c.crop_stage === block.status)),
    )
    .map((a) => ({ label: a.name, value: a.name }));
});

async function save(withLocation) {
  if (!doc.block || !doc.field_activity) return (error.value = "Choose a block and an activity.");
  const location = withLocation ? await getLocation() : {};
  await queueChange("Field Work Entry", { ...doc, workers: doc.workers.filter((w) => w.employee), ...location });
  router.push("/");
}
</script>
