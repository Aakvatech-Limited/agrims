<template>
  <PageHeader title="Harvest" back />
  <div class="flex-1 space-y-4 overflow-auto px-4 py-4">
    <FormControl v-model="doc.harvest_date" type="date" label="Date" />
    <FormControl v-model="doc.block" type="select" label="Block" :options="blockOptions" />
    <FormControl
      v-if="produceTypes.length"
      v-model="doc.produce_type"
      type="select"
      label="Produce type"
      :options="produceTypes"
    />
    <FormControl v-model="doc.harvest_type" type="select" label="Harvest type" :options="harvestTypes" />
    <p v-if="crop" class="text-sm text-ink-gray-6">
      Count in {{ crop.harvest_uom }} ({{ crop.kg_per_harvest_uom }} kg each)
    </p>
    <WorkerLines v-model="doc.workers" quantity tally />
    <FormControl v-model="doc.weighed_kg" type="number" label="Weighed kg (optional)" />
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
import { blockOptions, findBlock, findCrop, today } from "@/data/blocks";
import { getLocation } from "@/data/location";
import { queueChange } from "@/data/sync";

const harvestTypes = ["Piece Work", "House", "Credit"];
const router = useRouter();
const error = ref("");
const doc = reactive({
  harvest_date: today(),
  block: "",
  produce_type: "",
  harvest_type: "Piece Work",
  weighed_kg: null,
  workers: [],
});

const crop = computed(() => findCrop(findBlock(doc.block)?.crop));
const produceTypes = computed(() => crop.value?.produce_types || []);

async function save(withLocation) {
  const workers = doc.workers.filter((w) => w.employee && w.quantity);
  if (!doc.block || !workers.length) return (error.value = "Choose a block and add at least one worker count.");
  if (produceTypes.value.length && !doc.produce_type) return (error.value = "Choose the produce type.");
  const location = withLocation ? await getLocation() : {};
  await queueChange("Harvest Entry", { ...doc, workers, ...location });
  router.push("/");
}
</script>
