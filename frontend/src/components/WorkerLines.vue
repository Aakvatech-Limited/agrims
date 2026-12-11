<template>
  <div class="space-y-2">
    <div class="text-sm font-medium text-ink-gray-7">Workers</div>
    <div v-for="(row, index) in rows" :key="index" class="flex items-end gap-2">
      <FormControl
        class="flex-1"
        v-model="row.employee"
        type="combobox"
        :options="employeeOptions"
        placeholder="Employee"
      />
      <FormControl v-if="quantity" v-model="row.quantity" class="w-20" type="number" placeholder="Qty" />
      <FormControl v-if="tally" v-model="row.tally_marker" class="w-24" placeholder="Tally" />
      <Button variant="ghost" icon="x" @click="rows.splice(index, 1)" />
    </div>
    <Button label="Add worker" icon-left="plus" @click="rows.push({ employee: '' })" />
  </div>
</template>

<script setup>
import { Button, FormControl } from "frappe-ui";
import { computed } from "vue";

import { state } from "@/data/sync";

const rows = defineModel({ type: Array, default: () => [] });
defineProps({ quantity: Boolean, tally: Boolean });

const employeeOptions = computed(() =>
  (state.masters?.employees || []).map((e) => ({ label: `${e.employee_name} (${e.name})`, value: e.name })),
);
</script>
