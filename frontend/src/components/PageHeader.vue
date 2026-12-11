<template>
  <div class="flex items-center gap-2 border-b px-4 py-3">
    <Button v-if="back" variant="ghost" icon="arrow-left" @click="$router.push('/')" />
    <h1 class="flex-1 text-lg font-semibold text-ink-gray-9">{{ title }}</h1>
    <Badge :theme="state.online ? 'green' : 'orange'" :label="state.online ? 'Online' : 'Offline'" />
  </div>
</template>

<script setup>
import { Badge, Button } from "frappe-ui";

import { state } from "@/data/sync";

defineProps({ title: String, back: Boolean });
</script>
