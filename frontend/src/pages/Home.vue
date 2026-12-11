<template>
  <PageHeader title="Field capture" />
  <div class="flex-1 space-y-5 overflow-auto px-4 py-4">
    <div class="grid grid-cols-3 gap-2">
      <Button size="lg" label="Field work" icon-left="shovel" @click="$router.push('/field-work')" />
      <Button size="lg" label="Harvest" icon-left="sprout" @click="$router.push('/harvest')" />
      <Button size="lg" label="Attendance" icon-left="users" @click="$router.push('/attendance')" />
    </div>

    <div class="flex items-center gap-2">
      <span class="flex-1 text-sm text-ink-gray-6">
        {{ pendingCount }} waiting to sync
        <template v-if="state.lastSync"> · synced {{ state.lastSync.toLocaleTimeString() }}</template>
      </span>
      <Button label="Sync now" :loading="state.syncing" :disabled="!state.online" @click="syncNow" />
    </div>
    <ErrorMessage :message="state.message" />
    <p v-if="!state.masters" class="text-sm text-ink-gray-6">Connect once to download blocks, workers and activities.</p>

    <section class="space-y-2">
      <h2 class="text-base font-semibold text-ink-gray-8">This device</h2>
      <p v-if="!state.outbox.length" class="text-sm text-ink-gray-5">No entries yet.</p>
      <div v-for="change in state.outbox" :key="change.client_id" class="rounded border p-3">
        <div class="flex items-center gap-2">
          <span class="flex-1 text-sm font-medium text-ink-gray-8">{{ change.doctype }}</span>
          <Badge :theme="themes[change.status]" :label="labels[change.status]" />
        </div>
        <div class="text-sm text-ink-gray-6">{{ summary(change) }}<template v-if="change.name"> · {{ change.name }}</template></div>
        <div v-if="change.message" class="mt-1 text-sm text-ink-red-4">{{ change.message }}</div>
        <Button v-if="change.status === 'error'" class="mt-2" label="Retry" @click="retryChange(change)" />
      </div>
    </section>

    <section class="space-y-2">
      <h2 class="text-base font-semibold text-ink-gray-8">My records, last 7 days</h2>
      <div v-for="record in state.masters?.recent || []" :key="record.name" class="flex gap-2 text-sm">
        <span class="flex-1 text-ink-gray-8">{{ record.name }}</span>
        <span class="text-ink-gray-6">{{ record.date }}</span>
        <Badge :label="record.workflow_state || ['Draft', 'Submitted', 'Cancelled'][record.docstatus]" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { Badge, Button, ErrorMessage } from "frappe-ui";
import { computed } from "vue";

import PageHeader from "@/components/PageHeader.vue";
import { retryChange, state, syncNow } from "@/data/sync";

const themes = { pending: "orange", saved: "green", conflict: "red", error: "red" };
const labels = { pending: "Waiting", saved: "Saved as draft", conflict: "Already approved", error: "Needs fixing" };
const pendingCount = computed(() => state.outbox.filter((c) => c.status === "pending").length);

function summary({ doc }) {
  const date = doc.work_date || doc.harvest_date || doc.attendance_date;
  return [date, doc.block || doc.crew, doc.field_activity || doc.produce_type].filter(Boolean).join(" · ");
}
</script>
