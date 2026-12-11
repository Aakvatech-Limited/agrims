import { reactive } from "vue";

import { getAll, getItem, setItem } from "./store";

const BATCH_SIZE = 50;
const SYNC_INTERVAL_MS = 30000;

export const state = reactive({
  online: navigator.onLine,
  syncing: false,
  masters: null,
  outbox: [],
  lastSync: null,
  message: "",
});

async function call(method, body) {
  const response = await fetch(`/api/method/agrims.api.capture.${method}`, {
    method: body ? "POST" : "GET",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      "X-Frappe-CSRF-Token": window.csrf_token || window.boot?.csrf_token || "",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (response.status === 403) throw new Error("Log in again to sync.");
  if (!response.ok) throw new Error(`Server error ${response.status}`);
  return (await response.json()).message;
}

export async function loadLocal() {
  state.masters = (await getItem("masters", "all")) || null;
  state.outbox = (await getAll("outbox")).sort((a, b) => b.created - a.created);
}

export async function queueChange(doctype, doc) {
  const change = {
    client_id: crypto.randomUUID(),
    doctype,
    doc,
    status: "pending",
    created: Date.now(),
  };
  await setItem("outbox", change.client_id, change);
  await loadLocal();
  syncNow();
  return change;
}

export async function syncNow() {
  if (!navigator.onLine || state.syncing) return;
  state.syncing = true;
  state.message = "";
  try {
    const pending = state.outbox.filter((change) => change.status === "pending");
    for (let start = 0; start < pending.length; start += BATCH_SIZE) {
      const batch = pending.slice(start, start + BATCH_SIZE);
      const results = await call(
        "sync",
        { changes: batch.map(({ client_id, doctype, doc }) => ({ client_id, doctype, doc })) },
      );
      for (const result of results) {
        const change = batch.find((c) => c.client_id === result.client_id);
        await setItem("outbox", change.client_id, { ...change, ...result });
      }
    }
    await setItem("masters", "all", await call("get_masters"));
    state.lastSync = new Date();
  } catch (error) {
    state.message = error.message;
  } finally {
    state.syncing = false;
    await loadLocal();
  }
}

export async function retryChange(change) {
  await setItem("outbox", change.client_id, { ...change, status: "pending", message: "" });
  await loadLocal();
  syncNow();
}

export function startAutoSync() {
  loadLocal().then(syncNow);
  window.addEventListener("online", () => {
    state.online = true;
    syncNow();
  });
  window.addEventListener("offline", () => (state.online = false));
  setInterval(syncNow, SYNC_INTERVAL_MS);
}
