<script setup lang="ts">
// File policies (BE-FILE-006): every app's policies, as the code declares
// them and as this site tightens them: size limit, antivirus, file types,
// storage class. A Security Manager tightens one in a drawer (never loosens
// it); Auditors read.
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { roles } from "@shared/constants";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { Message } from "@shared/components/feedback";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { formatMiB } from "../../../../shared/utils";
import { policies } from "../../api/file_controls.api";
import type { PolicyRow } from "../../api/file_controls.api.types";
import TighteningForm from "../../components/TighteningForm/TighteningForm.vue";

const { t, locale } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.SECURITY_MANAGER, SYSTEM_MANAGER]);

type Row = PolicyRow & { key: string };
const rows = ref<Row[]>([]);
const loading = ref(true);
const failed = ref(false);
async function load(): Promise<void> {
  loading.value = true;
  try {
    rows.value = (await policies()).map((row) => ({ ...row, key: row.id }));
    failed.value = false;
  } catch {
    failed.value = true;
  } finally {
    loading.value = false;
  }
}
onMounted(load);

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "id",
    label: t("tcf_governance.file_controls.fields.policy"),
    sortable: true,
    filter: "text",
    card: "title",
  },
  { key: "app", label: t("tcf_governance.file_controls.fields.app"), sortable: true, card: "id" },
  {
    key: "max_size",
    label: t("tcf_governance.file_controls.fields.max_size"),
    field: (row) => row.effective.max_size,
    format: (value) => formatMiB(Number(value), locale.value),
    align: "end",
  },
  {
    key: "antivirus",
    label: t("tcf_governance.file_controls.fields.antivirus"),
    field: (row) => row.effective.antivirus,
    format: (value) => t(`tcf_governance.file_controls.antivirus.${String(value)}`),
  },
  {
    key: "allowed_types",
    label: t("tcf_governance.file_controls.fields.allowed_types"),
    field: (row) => row.effective.allowed_types,
    format: (value) =>
      Array.isArray(value) ? value.join(", ") : t("tcf_governance.file_controls.any_type"),
  },
  {
    key: "tightened",
    label: t("tcf_governance.file_controls.fields.tightened"),
    type: "status",
    statusRules: [
      { when: true, label: t("tcf_governance.file_controls.tightened"), tone: "info" },
      { when: "otherwise", label: t("tcf_governance.file_controls.as_declared"), tone: "neutral" },
    ],
    card: "status",
  },
]);

const selected = ref<PolicyRow>();
const open = computed({
  get: () => selected.value !== undefined,
  set: (value) => {
    if (!value) selected.value = undefined;
  },
});
const rowActions = (row: Row): MenuItem[] => [
  {
    key: editable ? "tighten" : "view",
    label: t(editable ? "tcf_governance.file_controls.tighten" : "tcf_governance.common.view"),
    icon: editable ? "tune" : "visibility",
    run: () => (selected.value = row),
  },
];
function saved(policy: PolicyRow): void {
  selected.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.file_controls.saved", { policy: policy.id }),
  });
  void load();
}
</script>

<template>
  <section class="file-policies-view">
    <PageHeader
      :title="t('tcf_governance.file_controls.policies.title')"
      :intro="t('tcf_governance.file_controls.policies.intro')"
    />
    <Message
      v-if="failed"
      class="file-policies-message"
      severity="danger"
      :text="t('tcf_governance.file_controls.policies.load_failed')"
    />
    <DataTable
      :rows="rows"
      :columns="columns"
      :loading="loading"
      :label="t('tcf_governance.file_controls.policies.title')"
      :empty-title="t('tcf_governance.file_controls.policies.empty')"
      :sort="[{ field: 'id', order: 'asc' }]"
      filter-row
      persist-key="tcf_governance.file_controls.policies"
      :row-actions="rowActions"
      @row-click="(row: Row) => (selected = row)"
    />
    <Drawer v-model:open="open" :title="selected?.id ?? ''" size="m">
      <TighteningForm
        v-if="selected"
        :key="selected.id"
        :policy="selected"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./FilePoliciesView.scss"></style>
