<script setup lang="ts">
// Retention classes (SEC-REC-001): how long each kind of record is kept,
// from when, and what happens to it then, with the doctypes and file
// policies using each class. Records Managers add, edit and delete unused
// classes; Auditors read them. Nothing is disposed of automatically yet
// (SEC-REC-003).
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
import { CLASSES, deleteClass } from "../../api/records_management.api";
import type { RetentionClassOut } from "../../api/records_management.api.types";
import RetentionClassForm from "../../components/RetentionClassForm/RetentionClassForm.vue";
import { recordsEditors } from "../../routes";

const { t } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.records_management.${key}`, values);
const editable = hasAnyRole(boot.session?.roles ?? [], recordsEditors);

const list = useTableList<RetentionClassOut>(CLASSES, (row) => row.code);
type Row = RetentionClassOut & { key: string | number };

const period = (row: RetentionClassOut) =>
  row.period_unit === "permanent"
    ? k("units.permanent")
    : k(`period.${row.period_unit}`, { n: row.retention_period });

const columns = computed<DataTableColumn<Row>[]>(() => [
  { key: "label", label: k("fields.label"), sortable: true, filter: "text", card: "title" },
  { key: "code", label: k("fields.code"), sortable: true, filter: "text", card: "id" },
  {
    key: "retention_period",
    label: k("fields.retention_period"),
    sortable: true,
    format: (_value, row) => period(row),
  },
  {
    key: "trigger",
    label: k("fields.trigger"),
    format: (value) => k(`triggers.${value as string}`),
  },
  {
    key: "disposition",
    label: k("fields.disposition"),
    format: (value) => k(`dispositions.${value as string}`),
  },
  {
    key: "used_by",
    label: k("fields.used_by"),
    format: (value) => String((value as string[]).length || "—"),
  },
]);

const rowActions = (row: Row): MenuItem[] => [
  {
    key: editable ? "edit" : "view",
    label: editable ? t("tcf_governance.common.edit") : t("tcf_governance.common.view"),
    icon: editable ? "edit" : "visibility",
    run: () => (editing.value = row),
  },
  ...(editable && row.can_delete
    ? [
        {
          key: "delete",
          label: k("classes.delete"),
          icon: "delete" as const,
          run: () => (deleting.value = row),
        },
      ]
    : []),
];

// undefined: closed; null: a new class; a row: that class.
const editing = ref<RetentionClassOut | null>();
const open = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});

function saved(value: RetentionClassOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.label }),
  });
  void list.reload();
}

const deleting = ref<Row>();
const confirmOpen = computed({
  get: () => deleting.value !== undefined,
  set: (value) => {
    if (!value) deleting.value = undefined;
  },
});
async function confirmDelete(): Promise<void> {
  const row = deleting.value;
  deleting.value = undefined;
  if (!row) return;
  try {
    await deleteClass(row.code);
    showToast({ severity: "success", summary: k("classes.deleted", { name: row.label }) });
  } catch {
    showToast({ severity: "danger", summary: k("classes.delete_failed") });
  }
  void list.reload();
}
</script>

<template>
  <section class="retention-classes-view">
    <PageHeader :title="k('classes.title')" :intro="k('classes.intro')">
      <template v-if="editable" #actions>
        <Button
          :label="k('classes.new')"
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
      :label="k('classes.title')"
      :empty-title="k('classes.empty')"
      :sort="[{ field: 'label', order: 'asc' }]"
      lazy
      persist-key="tcf_governance.records_management.classes"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => (editing = row)"
    />
    <Drawer v-model:open="open" :title="editing ? editing.label : k('classes.new')" size="m">
      <RetentionClassForm
        v-if="editing !== undefined"
        :key="editing?.code ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
    <ConfirmDialog
      v-model:open="confirmOpen"
      :title="k('classes.delete_title')"
      :message="k('classes.delete_message', { name: deleting?.label })"
      :confirm-label="k('classes.delete')"
      tone="danger"
      @confirm="confirmDelete"
    />
  </section>
</template>

<style scoped lang="scss" src="./RetentionClassesView.scss"></style>
