<script setup lang="ts">
// The audit trail (SEC-AUD-011): every event, newest first, filtered by time,
// event, category, user, record and channel; an event opens in a drawer with
// its changes. Export writes the filtered events as CSV (itself an audited
// read). The last daily chain check shows at the top (SEC-AUD-006).
import { computed, onMounted, ref, shallowRef } from "vue";
import { useI18n } from "vue-i18n";

import {
  DataTable,
  StatusIndicator,
  type DataTableColumn,
  type DataTableQuery,
} from "@shared/components/data";
import { Message } from "@shared/components/feedback";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import type { ListFilter, ListSort } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { downloadText, formatTimestamp } from "../../../../shared/utils";
import { EVENTS, exportEvents, lastCheck } from "../../api/audit_trail.api";
import type { AuditEventOut, ChainCheck } from "../../api/audit_trail.api.types";
import AuditEventDetail from "../../components/AuditEventDetail/AuditEventDetail.vue";

const { t, locale } = useI18n();

const CATEGORIES = ["data", "action", "read", "security", "configuration"] as const;
const CHANNELS = ["portal", "desk", "integration", "job", "system"] as const;

const list = useTableList<AuditEventOut>(EVENTS, (row) => row.name);
type Row = AuditEventOut & { key: string | number };

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "timestamp",
    label: t("tcf_governance.audit_trail.columns.timestamp"),
    sortable: true,
    filter: "date",
    format: (value) => formatTimestamp(value as string, locale.value),
    card: "title",
  },
  {
    key: "event",
    label: t("tcf_governance.audit_trail.columns.event"),
    sortable: true,
    filter: "text",
    card: "id",
  },
  {
    key: "category",
    label: t("tcf_governance.audit_trail.columns.category"),
    sortable: true,
    filter: "values",
    filterOptions: CATEGORIES.map((value) => ({
      value,
      label: t(`tcf_governance.audit_trail.categories.${value}`),
    })),
    format: (value) => t(`tcf_governance.audit_trail.categories.${String(value)}`),
    card: "status",
  },
  {
    key: "user",
    label: t("tcf_governance.audit_trail.columns.user"),
    sortable: true,
    filter: "text",
    card: "value",
  },
  {
    key: "ref_doctype",
    label: t("tcf_governance.audit_trail.columns.ref_doctype"),
    filter: "text",
  },
  { key: "ref_name", label: t("tcf_governance.audit_trail.columns.ref_name"), filter: "text" },
  {
    key: "channel",
    label: t("tcf_governance.audit_trail.columns.channel"),
    filter: "values",
    filterOptions: CHANNELS.map((value) => ({
      value,
      label: t(`tcf_governance.audit_trail.channels.${value}`),
    })),
    format: (value) => t(`tcf_governance.audit_trail.channels.${String(value)}`),
  },
]);

// The query the table last asked for: the export takes its filters and order.
const lastQuery = shallowRef<{ sort: ListSort[]; filters: Record<string, ListFilter> }>({
  sort: [],
  filters: {},
});
function onQuery(query: DataTableQuery): void {
  lastQuery.value = {
    sort: query.sort.map((sort) => ({ field: sort.field, order: sort.order })),
    filters: JSON.parse(JSON.stringify(query.filters)) as Record<string, ListFilter>,
  };
  list.onQuery(query);
}

// On a wide screen an event opens from its action; on a phone, a card opens on tap.
const rowActions = (row: Row): MenuItem[] => [
  {
    key: "view",
    label: t("tcf_governance.common.view"),
    icon: "visibility",
    run: () => (selected.value = row),
  },
];

const selected = ref<AuditEventOut>();
const open = computed({
  get: () => selected.value !== undefined,
  set: (value) => {
    if (!value) selected.value = undefined;
  },
});

const exporting = ref(false);
const exportFailed = ref(false);
async function exportCsv(): Promise<void> {
  exporting.value = true;
  exportFailed.value = false;
  try {
    const file = await exportEvents(lastQuery.value);
    downloadText(file.content, file.filename);
  } catch {
    exportFailed.value = true;
  } finally {
    exporting.value = false;
  }
}

const check = ref<ChainCheck>();
onMounted(async () => {
  try {
    check.value = await lastCheck();
  } catch {
    check.value = undefined;
  }
});
const chainState = computed(() => {
  if (!check.value) return undefined;
  if (!check.value.checked) return "unchecked";
  return check.value.intact ? "intact" : "broken";
});
const chainRules = computed(() => [
  { when: "intact", label: t("tcf_governance.audit_trail.chain.intact"), tone: "success" as const },
  {
    when: "broken",
    label: t("tcf_governance.audit_trail.chain.broken", { seq: check.value?.first_bad_seq ?? "?" }),
    tone: "danger" as const,
  },
  {
    when: "unchecked",
    label: t("tcf_governance.audit_trail.chain.unchecked"),
    tone: "neutral" as const,
  },
]);
const checkedAt = computed(() =>
  check.value?.verified_at
    ? t("tcf_governance.audit_trail.chain.checked_at", {
        time: formatTimestamp(check.value.verified_at, locale.value),
      })
    : undefined,
);
</script>

<template>
  <section class="audit-trail-view">
    <PageHeader
      :title="t('tcf_governance.audit_trail.title')"
      :intro="t('tcf_governance.audit_trail.intro')"
    >
      <template #actions>
        <span v-if="chainState" class="audit-trail-chain" :title="checkedAt">
          <StatusIndicator :value="chainState" :rules="chainRules" template="tag" />
          <span v-if="checkedAt" class="audit-trail-checked">{{ checkedAt }}</span>
        </span>
        <Button
          :label="t('tcf_governance.audit_trail.export')"
          :loading-label="t('tcf_governance.audit_trail.exporting')"
          :loading="exporting"
          icon="download"
          severity="secondary"
          fill="outlined"
          @click="exportCsv"
        />
      </template>
    </PageHeader>
    <Message
      v-if="exportFailed"
      class="audit-trail-message"
      severity="danger"
      :text="t('tcf_governance.audit_trail.export_failed')"
    />
    <DataTable
      :rows="list.rows.value"
      :columns="columns"
      :total="list.total.value"
      :loading="list.loading.value"
      :label="t('tcf_governance.audit_trail.label')"
      :empty-title="t('tcf_governance.audit_trail.empty')"
      :sort="[{ field: 'timestamp', order: 'desc' }]"
      :rows-per-page="50"
      lazy
      filter-row
      persist-key="tcf_governance.audit_trail.events"
      :row-actions="rowActions"
      @query="onQuery"
      @row-click="(row: Row) => (selected = row)"
    />
    <Drawer v-model:open="open" :title="t('tcf_governance.audit_trail.detail.title')" size="l">
      <AuditEventDetail v-if="selected" :event="selected" />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./AuditTrailView.scss"></style>
