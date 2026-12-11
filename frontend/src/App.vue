<template>
  <FrappeUIProvider>
    <div class="mx-auto flex h-full max-w-xl flex-col">
      <router-view :key="$route.fullPath" />
    </div>
  </FrappeUIProvider>
</template>

<script setup>
import { FrappeUIProvider } from "frappe-ui";
</script>
