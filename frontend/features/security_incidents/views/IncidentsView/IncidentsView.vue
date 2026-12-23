<script setup lang="ts">
// Security incidents (SEC-INC-001…004): every incident, recorded by hand or
// raised by core's detectors, with its next reporting deadline and the
// overdue ones marked. Security Managers and the Data Protection Officer
// record and update them in a drawer; Auditors read them.
import { computed, ref, shallowRef } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { DataTable, type DataTableColumn, type StatusRule } from "@shared/components/data";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { formatTimestamp } from "../../../../shared/utils";
import { INCIDENTS, loadIncident } from "../../api/security_incidents.api";
import type { IncidentOut, IncidentRow } from "../../api/security_incidents.api.types";
import IncidentForm from "../../components/IncidentForm/IncidentForm.vue";
import { incidentEditors } from "../../routes";

const { t, locale } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.security_incidents.${key}`, values);
const editable = hasAnyRole(boot.session?.roles ?? [], incidentEditors);

const list = useTableList<IncidentRow>(INCIDENTS, (row) => row.name);
type Row = IncidentRow & { key: string | number };

const STATUS_TONES = {
  Candidate: "warning",
  Open: "danger",
  Contained: "warning",
  Closed: "neutral",
  Dismissed: "neutral",
} as const;
const SEVERITY_TONES = {
  Unassessed: "neutral",
  Low: "info",
  Medium: "warning",
  High: "danger",
  Critical: "danger",
} as const;
const rules = (group: string, tones: Record<string, StatusRule["tone"]>): StatusRule[] => [
  ...Object.entries(tones).map(([when, tone]) => ({ when, tone, label: k(`${group}.${when}`) })),
  { when: "otherwise", label: "—", tone: "neutral" },
];

const columns = computed<DataTableColumn<Row>[]>(() => [
  { key: "name", label: k("fields.name"), sortable: true, card: "id" },
  { key: "title", label: k("fields.title"), sortable: true, filter: "text", card: "title" },
  {
    key: "status",
    label: k("fields.status"),
    sortable: true,
    type: "status",
    statusRules: rules("statuses", STATUS_TONES),
  },
  {
    key: "severity",
    label: k("fields.severity"),
    sortable: true,
    type: "status",
    statusRules: rules("severities", SEVERITY_TONES),
  },
  {
    key: "detected_at",
    label: k("fields.detected_at"),
    sortable: true,
    format: (value) => formatTimestamp(value as string | null, locale.value),
  },
  {
    key: "personal_data_involved",
    label: k("fields.personal_data"),
    type: "status",
    statusRules: [
      { when: true, label: k("yes"), tone: "warning" },
      { when: "otherwise", label: k("no"), tone: "neutral" },
    ],
  },
  {
    key: "next_due",
    label: k("fields.next_due"),
    format: (value, row) => {
      const due = formatTimestamp(value as string | null, locale.value);
      if (!due) return "—";
      return row.overdue ? k("overdue_on", { due }) : due;
    },
  },
]);

// undefined: closed; null: a new incident; else the incident, loaded whole.
const editing = shallowRef<IncidentOut | null>();
const loadingName = ref<string>();
async function openIncident(row: { name: string }): Promise<void> {
  loadingName.value = row.name;
  try {
    editing.value = await loadIncident(row.name);
  } catch {
    showToast({ severity: "danger", summary: k("load_failed") });
  } finally {
    loadingName.value = undefined;
  }
}
const open = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});

const rowActions = (row: Row): MenuItem[] => [
  editable
    ? {
        key: "edit",
        label: t("tcf_governance.common.edit"),
        icon: "edit",
        run: () => void openIncident(row),
      }
    : {
        key: "view",
        label: t("tcf_governance.common.view"),
        icon: "visibility",
        run: () => void openIncident(row),
      },
];

function saved(value: IncidentOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.name }),
  });
  void list.reload();
}
</script>

<template>
  <section class="incidents-view">
    <PageHeader :title="k('title')" :intro="k('intro')">
      <template v-if="editable" #actions>
        <Button
          :label="k('new')"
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
      :label="k('title')"
      :empty-title="k('empty')"
      :sort="[{ field: 'detected_at', order: 'desc' }]"
      lazy
      persist-key="tcf_governance.security_incidents.incidents"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => openIncident(row)"
    />
    <Drawer
      v-model:open="open"
      :title="editing ? `${editing.name} · ${editing.title}` : k('new')"
      size="m"
    >
      <IncidentForm
        v-if="editing !== undefined"
        :key="editing?.name ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./IncidentsView.scss"></style>
