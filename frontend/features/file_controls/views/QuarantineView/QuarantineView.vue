<script setup lang="ts">
// Quarantine (guide 208 §4): the files the antivirus has not released,
// waiting for a scan, infected or failed, with what the scanner found.
// Metadata only: no file opens from here. Security Managers and Auditors
// read it.
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import { DataTable, type DataTableColumn } from "@shared/components/data";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { formatMiB, formatTimestamp } from "../../../../shared/utils";
import { QUARANTINE } from "../../api/file_controls.api";
import type { QuarantinedFile } from "../../api/file_controls.api.types";

const { t, locale } = useI18n();

const list = useTableList<QuarantinedFile>(QUARANTINE, (row) => row.name);
type Row = QuarantinedFile & { key: string | number };

const STATUSES = ["pending", "infected", "failed"] as const;

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "file_name",
    label: t("tcf_governance.file_controls.fields.file_name"),
    sortable: true,
    filter: "text",
    format: (value, row) => (value ? String(value) : row.name),
    card: "title",
  },
  {
    key: "scan_status",
    label: t("tcf_governance.file_controls.fields.scan_status"),
    type: "status",
    sortable: true,
    filter: "values",
    filterOptions: STATUSES.map((value) => ({
      value,
      label: t(`tcf_governance.file_controls.scan.${value}`),
    })),
    statusRules: [
      { when: "infected", label: t("tcf_governance.file_controls.scan.infected"), tone: "danger" },
      { when: "failed", label: t("tcf_governance.file_controls.scan.failed"), tone: "warning" },
      { when: "otherwise", label: t("tcf_governance.file_controls.scan.pending"), tone: "info" },
    ],
    card: "status",
  },
  { key: "scan_detail", label: t("tcf_governance.file_controls.fields.scan_detail") },
  {
    key: "attached_to_doctype",
    label: t("tcf_governance.file_controls.fields.attached_to"),
    format: (_value, row) =>
      row.attached_to_doctype ? `${row.attached_to_doctype} ${row.attached_to_name ?? ""}` : "—",
    card: "id",
  },
  {
    key: "uploaded_by",
    label: t("tcf_governance.file_controls.fields.uploaded_by"),
    filter: "text",
  },
  {
    key: "uploaded_on",
    label: t("tcf_governance.file_controls.fields.uploaded_on"),
    sortable: true,
    filter: "date",
    format: (value) => formatTimestamp(String(value), locale.value),
  },
  {
    key: "size",
    label: t("tcf_governance.file_controls.fields.size"),
    sortable: true,
    align: "end",
    format: (value) => (value ? formatMiB(Number(value), locale.value) : "—"),
  },
]);
</script>

<template>
  <section class="quarantine-view">
    <PageHeader
      :title="t('tcf_governance.file_controls.quarantine.title')"
      :intro="t('tcf_governance.file_controls.quarantine.intro')"
    />
    <DataTable
      :rows="list.rows.value"
      :columns="columns"
      :total="list.total.value"
      :loading="list.loading.value"
      :label="t('tcf_governance.file_controls.quarantine.title')"
      :empty-title="t('tcf_governance.file_controls.quarantine.empty')"
      :sort="[{ field: 'uploaded_on', order: 'desc' }]"
      lazy
      filter-row
      persist-key="tcf_governance.file_controls.quarantine"
      @query="list.onQuery"
    />
  </section>
</template>

<style scoped lang="scss" src="./QuarantineView.scss"></style>
