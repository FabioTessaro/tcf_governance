<script setup lang="ts">
// Accounts (SEC-BASE-010): every account with its type, roles and last
// sign-in, for the access review; the review exports as CSV (audited). An
// Access Manager opens an account to turn it on or off and grant the
// assignable roles, and creates internal accounts; Auditors read.
import { computed, onMounted, ref, shallowRef } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { roles } from "@shared/constants";
import { DataTable, type DataTableColumn, type DataTableQuery } from "@shared/components/data";
import { Message } from "@shared/components/feedback";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot, type ListFilter, type ListSort } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { downloadText, formatTimestamp } from "../../../../shared/utils";
import { ACCOUNTS, assignable, exportReview } from "../../api/access_management.api";
import type { AccountOut } from "../../api/access_management.api.types";
import AccountDetail from "../../components/AccountDetail/AccountDetail.vue";
import AccountForm from "../../components/AccountForm/AccountForm.vue";

const { t, locale } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.ACCESS_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<AccountOut>(ACCOUNTS, (row) => row.user);
type Row = AccountOut & { key: string | number };

const assignableRoles = ref<string[]>([]);
onMounted(async () => {
  try {
    assignableRoles.value = await assignable();
  } catch {
    assignableRoles.value = [];
  }
});

const typeOf = (row: AccountOut) =>
  row.service_account ? "service" : row.user_type === "System User" ? "internal" : "external";

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "full_name",
    label: t("tcf_governance.access_management.fields.name"),
    sortable: true,
    filter: "text",
    format: (_value, row) => row.full_name || row.user,
    card: "title",
  },
  {
    key: "user",
    label: t("tcf_governance.access_management.fields.user"),
    sortable: true,
    filter: "text",
    card: "id",
  },
  {
    key: "user_type",
    label: t("tcf_governance.access_management.fields.user_type"),
    format: (_value, row) => t(`tcf_governance.access_management.types.${typeOf(row)}`),
  },
  {
    key: "roles",
    label: t("tcf_governance.access_management.fields.roles"),
    format: (value) => (value as string[]).join(", ") || "—",
  },
  {
    key: "enabled",
    label: t("tcf_governance.access_management.fields.enabled"),
    type: "status",
    statusRules: [
      { when: true, label: t("tcf_governance.common.active"), tone: "success" },
      { when: "otherwise", label: t("tcf_governance.access_management.disabled"), tone: "neutral" },
    ],
    card: "status",
  },
  {
    key: "last_login",
    label: t("tcf_governance.access_management.fields.last_login"),
    sortable: true,
    format: (value) =>
      value
        ? formatTimestamp(String(value), locale.value)
        : t("tcf_governance.access_management.never"),
  },
]);

const rowActions = (row: Row): MenuItem[] => [
  editable && row.manageable
    ? {
        key: "edit",
        label: t("tcf_governance.common.edit"),
        icon: "edit",
        run: () => (selected.value = row),
      }
    : {
        key: "view",
        label: t("tcf_governance.common.view"),
        icon: "visibility",
        run: () => (selected.value = row),
      },
];

// undefined: closed; a row: that account.
const selected = ref<AccountOut>();
const detailOpen = computed({
  get: () => selected.value !== undefined,
  set: (value) => {
    if (!value) selected.value = undefined;
  },
});
function changed(account: AccountOut): void {
  selected.value = account;
  void list.reload();
}

const creating = ref(false);
function created(account: AccountOut): void {
  creating.value = false;
  showToast({
    severity: "success",
    summary: t("tcf_governance.access_management.accounts.created", { user: account.user }),
  });
  void list.reload();
}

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

const exporting = ref(false);
const exportFailed = ref(false);
async function exportCsv(): Promise<void> {
  exporting.value = true;
  exportFailed.value = false;
  try {
    const file = await exportReview(lastQuery.value);
    downloadText(file.content, file.filename);
  } catch {
    exportFailed.value = true;
  } finally {
    exporting.value = false;
  }
}
</script>

<template>
  <section class="accounts-view">
    <PageHeader
      :title="t('tcf_governance.access_management.accounts.title')"
      :intro="t('tcf_governance.access_management.accounts.intro')"
    >
      <template #actions>
        <Button
          :label="t('tcf_governance.access_management.accounts.export')"
          :loading-label="t('tcf_governance.access_management.accounts.exporting')"
          :loading="exporting"
          icon="download"
          severity="secondary"
          fill="outlined"
          @click="exportCsv"
        />
        <Button
          v-if="editable"
          :label="t('tcf_governance.access_management.accounts.new')"
          icon="add"
          severity="primary"
          fill="solid"
          @click="creating = true"
        />
      </template>
    </PageHeader>
    <Message
      v-if="exportFailed"
      class="accounts-message"
      severity="danger"
      :text="t('tcf_governance.access_management.accounts.export_failed')"
    />
    <DataTable
      :rows="list.rows.value"
      :columns="columns"
      :total="list.total.value"
      :loading="list.loading.value"
      :label="t('tcf_governance.access_management.accounts.title')"
      :empty-title="t('tcf_governance.access_management.accounts.empty')"
      :sort="[{ field: 'user', order: 'asc' }]"
      lazy
      filter-row
      persist-key="tcf_governance.access_management.accounts"
      :row-actions="rowActions"
      @query="onQuery"
      @row-click="(row: Row) => (selected = row)"
    />
    <Drawer v-model:open="detailOpen" :title="selected?.full_name || selected?.user || ''" size="m">
      <AccountDetail
        v-if="selected"
        :key="selected.user"
        :account="selected"
        :editable="editable"
        :assignable="assignableRoles"
        @changed="changed"
      />
    </Drawer>
    <Drawer
      v-model:open="creating"
      :title="t('tcf_governance.access_management.accounts.new')"
      size="m"
    >
      <AccountForm v-if="creating" :assignable="assignableRoles" @saved="created" />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./AccountsView.scss"></style>
