<script setup lang="ts">
// Integration clients (BE-API-011…013): the external systems that call the
// integration API, the party each acts for, its scopes and whether it holds
// a key. An Integration Manager adds and edits clients, rotates a key (the
// secret shows once) and revokes one after a confirmation; Auditors read.
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { roles } from "@shared/constants";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { ConfirmDialog, Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { CLIENTS, revokeKey } from "../../api/integration_clients.api";
import type { ClientOut } from "../../api/integration_clients.api.types";
import ClientForm from "../../components/ClientForm/ClientForm.vue";
import RotateKeyDialog from "../../components/RotateKeyDialog/RotateKeyDialog.vue";

const { t } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.INTEGRATION_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<ClientOut>(CLIENTS, (row) => row.client_name);
type Row = ClientOut & { key: string | number };

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "client_name",
    label: t("tcf_governance.integration_clients.fields.client_name"),
    sortable: true,
    filter: "text",
    card: "title",
  },
  {
    key: "party",
    label: t("tcf_governance.integration_clients.fields.party"),
    sortable: true,
    format: (_value, row) => row.party_name || row.party,
    card: "id",
  },
  {
    key: "scopes",
    label: t("tcf_governance.integration_clients.fields.scopes"),
    format: (value) => (value as string[]).join(", ") || "—",
  },
  {
    key: "rate_limit",
    label: t("tcf_governance.integration_clients.fields.rate_limit"),
    type: "number",
    sortable: true,
  },
  {
    key: "has_key",
    label: t("tcf_governance.integration_clients.fields.has_key"),
    type: "status",
    statusRules: [
      { when: true, label: t("tcf_governance.integration_clients.keys.has_key"), tone: "info" },
      {
        when: "otherwise",
        label: t("tcf_governance.integration_clients.keys.no_key"),
        tone: "neutral",
      },
    ],
  },
  {
    key: "enabled",
    label: t("tcf_governance.integration_clients.fields.enabled"),
    type: "status",
    statusRules: [
      { when: true, label: t("tcf_governance.common.active"), tone: "success" },
      { when: "otherwise", label: t("tcf_governance.common.inactive"), tone: "neutral" },
    ],
    card: "status",
  },
]);

// undefined: closed; null: a new client; a row: that client.
const editing = ref<ClientOut | null>();
const formOpen = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});
function saved(value: ClientOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.client_name }),
  });
  void list.reload();
}

const rotating = ref<ClientOut>();
const rotateOpen = ref(false);
function rotate(row: ClientOut): void {
  rotating.value = row;
  rotateOpen.value = true;
}

const revoking = ref<ClientOut>();
const revokeOpen = computed({
  get: () => revoking.value !== undefined,
  set: (value) => {
    if (!value) revoking.value = undefined;
  },
});
async function confirmRevoke(): Promise<void> {
  const row = revoking.value;
  revoking.value = undefined;
  if (!row) return;
  try {
    await revokeKey(row.client_name, null);
    showToast({
      severity: "success",
      summary: t("tcf_governance.integration_clients.keys.revoked"),
    });
  } catch {
    showToast({
      severity: "danger",
      summary: t("tcf_governance.integration_clients.keys.revoke_failed"),
    });
  }
  void list.reload();
}

const rowActions = (row: Row): MenuItem[] =>
  editable
    ? [
        {
          key: "edit",
          label: t("tcf_governance.common.edit"),
          icon: "edit",
          run: () => (editing.value = row),
        },
        {
          key: "rotate",
          label: t("tcf_governance.integration_clients.keys.rotate"),
          icon: "key",
          run: () => rotate(row),
        },
        ...(row.has_key
          ? [
              {
                key: "revoke",
                label: t("tcf_governance.integration_clients.keys.revoke"),
                icon: "block" as const,
                danger: true,
                run: () => (revoking.value = row),
              },
            ]
          : []),
      ]
    : [
        {
          key: "view",
          label: t("tcf_governance.common.view"),
          icon: "visibility",
          run: () => (editing.value = row),
        },
      ];
</script>

<template>
  <section class="clients-view">
    <PageHeader
      :title="t('tcf_governance.integration_clients.title')"
      :intro="t('tcf_governance.integration_clients.intro')"
    >
      <template v-if="editable" #actions>
        <Button
          :label="t('tcf_governance.integration_clients.new')"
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
      :label="t('tcf_governance.integration_clients.title')"
      :empty-title="t('tcf_governance.integration_clients.empty')"
      :sort="[{ field: 'client_name', order: 'asc' }]"
      lazy
      filter-row
      persist-key="tcf_governance.integration_clients.clients"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => (editing = row)"
    />
    <Drawer
      v-model:open="formOpen"
      :title="editing ? editing.client_name : t('tcf_governance.integration_clients.new')"
      size="m"
    >
      <ClientForm
        v-if="editing !== undefined"
        :key="editing?.client_name ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
    <RotateKeyDialog v-model:open="rotateOpen" :client="rotating" @rotated="list.reload()" />
    <ConfirmDialog
      v-model:open="revokeOpen"
      :title="t('tcf_governance.integration_clients.keys.revoke_title')"
      :message="
        t('tcf_governance.integration_clients.keys.revoke_message', {
          client: revoking?.client_name,
        })
      "
      :confirm-label="t('tcf_governance.integration_clients.keys.revoke')"
      tone="danger"
      @confirm="confirmRevoke"
    />
  </section>
</template>

<style scoped lang="scss" src="./ClientsView.scss"></style>
