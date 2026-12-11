<template>
  <div class="space-y-3 border-t px-4 py-3">
    <FormControl v-model="withLocation" type="checkbox" label="Add my GPS location" />
    <ErrorMessage :message="error" />
    <Button variant="solid" class="w-full" size="lg" label="Save draft" :loading="saving" @click="emit('save', withLocation)" />
  </div>
</template>

<script setup>
import { Button, ErrorMessage, FormControl } from "frappe-ui";
import { ref } from "vue";

defineProps({ error: String, saving: Boolean });
const emit = defineEmits(["save"]);
const withLocation = ref(false);
</script>
