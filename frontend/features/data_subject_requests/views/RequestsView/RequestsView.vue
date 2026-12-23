<script setup lang="ts">
// Data-subject requests (SEC-PRIV-004): every request with its status and
// its deadline, the overdue ones marked. The Data Protection Officer records
// a request from any channel in a drawer and opens one to handle it;
// Auditors read them, without who asked (masked by the server).
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";

import { hasAnyRole } from "@sdk";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { formatTimestamp } from "../../../../shared/utils";
import { REQUESTS } from "../../api/data_subject_requests.api";
import type { RequestOut, RequestRow } from "../../api/data_subject_requests.api.types";
import RequestForm from "../../components/RequestForm/RequestForm.vue";
import { useRequestTexts } from "../../composables/useRequestTexts";
import { REQUEST_ROUTE, requestHandlers } from "../../routes";

const { t, locale } = useI18n();
const k = (key: string) => t(`tcf_governance.data_subject_requests.${key}`);
const texts = useRequestTexts();
const router = useRouter();
const handles = hasAnyRole(boot.session?.roles ?? [], requestHandlers);

const list = useTableList<RequestRow>(REQUESTS, (row) => row.name);
type Row = RequestRow & { key: string | number };

const columns = computed<DataTableColumn<Row>[]>(() => [
  { key: "name", label: k("fields.name"), sortable: true, filter: "text", card: "id" },
  {
    key: "requester_name",
    label: k("fields.requester_name"),
    format: (value) => (value as string | null) || "—",
    card: "title",
  },
  {
    key: "request_type",
    label: k("fields.request_type"),
    sortable: true,
    format: (value) => texts.type(value as string),
  },
  {
    key: "status",
    label: k("fields.status"),
    sortable: true,
    type: "status",
    statusRules: texts.statusRules,
  },
  {
    key: "received_on",
    label: k("fields.received_on"),
    sortable: true,
    format: (value) => formatTimestamp(value as string, locale.value),
  },
  {
    key: "due_on",
    label: k("fields.due_on"),
    sortable: true,
    format: (value) => formatTimestamp(value as string | null, locale.value) || "—",
  },
  {
    key: "overdue",
    label: k("fields.deadline"),
    type: "status",
    statusRules: [
      { when: true, label: k("overdue"), tone: "danger" },
      {
        when: (_value, row) => Boolean((row as Row | undefined)?.extended),
        label: k("extended"),
        tone: "warning",
      },
      { when: "otherwise", label: k("on_time"), tone: "neutral" },
    ],
  },
]);

function openRequest(row: { name: string }): void {
  void router.push({ name: REQUEST_ROUTE, params: { name: row.name } });
}

const rowActions = (row: Row): MenuItem[] => [
  {
    key: "open",
    label: t("tcf_governance.common.view"),
    icon: "visibility",
    run: () => openRequest(row),
  },
];

const creating = ref(false);
function created(request: RequestOut): void {
  creating.value = false;
  openRequest(request);
}
</script>

<template>
  <section class="requests-view">
    <PageHeader :title="k('title')" :intro="k('intro')">
      <template v-if="handles" #actions>
        <Button
          :label="k('new')"
          icon="add"
          severity="primary"
          fill="solid"
          @click="creating = true"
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
      :sort="[{ field: 'received_on', order: 'desc' }]"
      lazy
      persist-key="tcf_governance.data_subject_requests.requests"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="openRequest"
    />
    <Drawer v-model:open="creating" :title="k('new')" size="m">
      <RequestForm v-if="creating" @saved="created" />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./RequestsView.scss"></style>
