<script setup lang="ts">
// Legal holds (SEC-REC-004): records kept unchanged for a dispute, an audit
// or an investigation, whatever their retention says, and never erased.
// Records Managers place, edit and release holds; Auditors read them.
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { ConfirmDialog, Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { formatTimestamp } from "../../../../shared/utils";
import { HOLDS, releaseHold } from "../../api/records_management.api";
import type { LegalHoldOut } from "../../api/records_management.api.types";
import LegalHoldForm from "../../components/LegalHoldForm/LegalHoldForm.vue";
import { recordsEditors } from "../../routes";

const { t, locale } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.records_management.${key}`, values);
const editable = hasAnyRole(boot.session?.roles ?? [], recordsEditors);

const list = useTableList<LegalHoldOut>(HOLDS, (row) => row.name);
type Row = LegalHoldOut & { key: string | number };

const covers = (row: LegalHoldOut) => {
  if (row.scope_type === "Party") return row.party_name || row.party || "—";
  if (row.scope_type === "Doctype") return k("all_of", { doctype: row.reference_doctype });
  return `${row.reference_doctype} · ${row.reference_name}`;
};
const when = (value?: string | null) => formatTimestamp(value, locale.value);

const columns = computed<DataTableColumn<Row>[]>(() => [
  { key: "name", label: k("fields.name"), sortable: true, card: "id" },
  { key: "title", label: k("fields.title"), sortable: true, filter: "text", card: "title" },
  {
    key: "status",
    label: k("fields.status"),
    sortable: true,
    type: "status",
    statusRules: [
      { when: "Active", label: k("statuses.Active"), tone: "warning" },
      { when: "otherwise", label: k("statuses.Released"), tone: "neutral" },
    ],
  },
  {
    key: "scope_type",
    label: k("fields.scope_type"),
    format: (value) => k(`scopes.${value as string}`),
  },
  { key: "reference_name", label: k("fields.covers"), format: (_value, row) => covers(row) },
  {
    key: "from_date",
    label: k("fields.period"),
    format: (_value, row) =>
      row.from_date || row.to_date
        ? `${when(row.from_date) || "…"} – ${when(row.to_date) || "…"}`
        : k("open_ended"),
  },
  { key: "hold_owner", label: k("fields.hold_owner") },
]);

const rowActions = (row: Row): MenuItem[] => [
  {
    key: editable && row.status === "Active" ? "edit" : "view",
    label:
      editable && row.status === "Active"
        ? t("tcf_governance.common.edit")
        : t("tcf_governance.common.view"),
    icon: editable && row.status === "Active" ? "edit" : "visibility",
    run: () => (editing.value = row),
  },
  ...(editable && row.status === "Active"
    ? [
        {
          key: "release",
          label: k("holds.release"),
          icon: "lock_open" as const,
          run: () => (releasing.value = row),
        },
      ]
    : []),
];

// undefined: closed; null: a new hold; a row: that hold.
const editing = ref<LegalHoldOut | null>();
const open = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});

function saved(value: LegalHoldOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.title }),
  });
  void list.reload();
}

const releasing = ref<Row>();
const confirmOpen = computed({
  get: () => releasing.value !== undefined,
  set: (value) => {
    if (!value) releasing.value = undefined;
  },
});
async function confirmRelease(): Promise<void> {
  const row = releasing.value;
  releasing.value = undefined;
  if (!row) return;
  try {
    await releaseHold(row.name);
    showToast({ severity: "success", summary: k("holds.released", { name: row.title }) });
  } catch {
    showToast({ severity: "danger", summary: k("holds.release_failed") });
  }
  void list.reload();
}
</script>

<template>
  <section class="legal-holds-view">
    <PageHeader :title="k('holds.title')" :intro="k('holds.intro')">
      <template v-if="editable" #actions>
        <Button
          :label="k('holds.new')"
          icon="add"
          severity="primary"
          fill="solid"
          @click="editing = null"
        />
      </template>
    </PageHeader>
    <DataTable
      :rows="list.rows.value"
      :columns="columns"
      :total="list.total.value"
      :loading="list.loading.value"
      :label="k('holds.title')"
      :empty-title="k('holds.empty')"
      :sort="[{ field: 'name', order: 'desc' }]"
      lazy
      persist-key="tcf_governance.records_management.holds"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => (editing = row)"
    />
    <Drawer v-model:open="open" :title="editing ? editing.title : k('holds.new')" size="m">
      <LegalHoldForm
        v-if="editing !== undefined"
        :key="editing?.name ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
    <ConfirmDialog
      v-model:open="confirmOpen"
      :title="k('holds.release_title')"
      :message="k('holds.release_message', { name: releasing?.title })"
      :confirm-label="k('holds.release')"
      @confirm="confirmRelease"
    />
  </section>
</template>

<style scoped lang="scss" src="./LegalHoldsView.scss"></style>
