<script setup lang="ts">
// Authorisations (DOM-CLS-003): who may see records of a level that requires
// one, why, and until when. Security Managers grant them in a drawer and
// revoke them from a row's menu, after a confirmation; Auditors read them.
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { roles } from "@shared/constants";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { ConfirmDialog, Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { formatDate } from "@shared/utils";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { AUTHORISATIONS, revoke } from "../../api/classification_levels.api";
import type { AuthorisationOut } from "../../api/classification_levels.api.types";
import AuthorisationForm from "../../components/AuthorisationForm/AuthorisationForm.vue";

const { t, locale } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.SECURITY_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<AuthorisationOut>(AUTHORISATIONS, (row) => row.name);
type Row = AuthorisationOut & { key: string | number };

const date = (value: unknown) => (value ? formatDate(String(value), locale.value) : "—");

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "user",
    label: t("tcf_governance.classification_levels.fields.user"),
    sortable: true,
    filter: "text",
    format: (_value, row) => row.full_name || row.user,
    card: "title",
  },
  {
    key: "classification_level",
    label: t("tcf_governance.classification_levels.fields.level"),
    sortable: true,
    filter: "text",
    card: "id",
  },
  { key: "reason", label: t("tcf_governance.classification_levels.fields.reason") },
  {
    key: "valid_from",
    label: t("tcf_governance.classification_levels.fields.valid_from"),
    sortable: true,
    filter: "date",
    format: date,
  },
  {
    key: "valid_to",
    label: t("tcf_governance.classification_levels.fields.valid_to"),
    sortable: true,
    filter: "date",
    format: date,
  },
  {
    key: "active",
    label: t("tcf_governance.classification_levels.fields.active"),
    type: "status",
    statusRules: [
      { when: true, label: t("tcf_governance.common.active"), tone: "success" },
      { when: "otherwise", label: t("tcf_governance.common.inactive"), tone: "neutral" },
    ],
    card: "status",
  },
]);

const rowActions = (row: Row): MenuItem[] =>
  editable && (!row.valid_to || row.valid_to >= today())
    ? [
        {
          key: "revoke",
          label: t("tcf_governance.classification_levels.authorisations.revoke"),
          icon: "block",
          danger: true,
          run: () => {
            revoking.value = row;
          },
        },
      ]
    : [];

function today(): string {
  return new Date().toISOString().slice(0, 10);
}

const granting = ref(false);
function granted(): void {
  granting.value = false;
  showToast({
    severity: "success",
    summary: t("tcf_governance.classification_levels.authorisations.granted"),
  });
  void list.reload();
}

const revoking = ref<Row>();
const confirmOpen = computed({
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
    await revoke(row.name);
    showToast({
      severity: "success",
      summary: t("tcf_governance.classification_levels.authorisations.revoked"),
    });
  } catch {
    showToast({
      severity: "danger",
      summary: t("tcf_governance.classification_levels.authorisations.revoke_failed"),
    });
  }
  void list.reload();
}
</script>

<template>
  <section class="authorisations-view">
    <PageHeader
      :title="t('tcf_governance.classification_levels.authorisations.title')"
      :intro="t('tcf_governance.classification_levels.authorisations.intro')"
    >
      <template v-if="editable" #actions>
        <Button
          :label="t('tcf_governance.classification_levels.authorisations.new')"
          icon="add"
          severity="primary"
          fill="solid"
          @click="granting = true"
        />
      </template>
    </PageHeader>
    <DataTable
      :rows="list.rows.value"
      :columns="columns"
      :total="list.total.value"
      :loading="list.loading.value"
      :label="t('tcf_governance.classification_levels.authorisations.title')"
      :empty-title="t('tcf_governance.classification_levels.authorisations.empty')"
      :sort="[{ field: 'valid_from', order: 'desc' }]"
      :row-actions="rowActions"
      lazy
      filter-row
      persist-key="tcf_governance.classification_levels.authorisations"
      @query="list.onQuery"
    />
    <Drawer
      v-model:open="granting"
      :title="t('tcf_governance.classification_levels.authorisations.new')"
      size="m"
    >
      <AuthorisationForm v-if="granting" @saved="granted" />
    </Drawer>
    <ConfirmDialog
      v-model:open="confirmOpen"
      :title="t('tcf_governance.classification_levels.authorisations.revoke_title')"
      :message="
        t('tcf_governance.classification_levels.authorisations.revoke_message', {
          user: revoking?.full_name || revoking?.user,
          level: revoking?.classification_level,
        })
      "
      :confirm-label="t('tcf_governance.classification_levels.authorisations.revoke')"
      tone="danger"
      @confirm="confirmRevoke"
    />
  </section>
</template>

<style scoped lang="scss" src="./AuthorisationsView.scss"></style>
