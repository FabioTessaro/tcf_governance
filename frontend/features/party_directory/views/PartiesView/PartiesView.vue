<script setup lang="ts">
// The party directory (DOM-PTY-001…011): every organisation and person the
// platform deals with, by type. A Party Manager adds and edits parties,
// their identifiers and members in a drawer; Auditors open them read-only.
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { roles } from "@shared/constants";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { Message } from "@shared/components/feedback";
import { Stack } from "@shared/components/layout";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { PARTIES, options as loadOptions, party as loadParty } from "../../api/party_directory.api";
import type { PartyOptions, PartyOut, PartyRow } from "../../api/party_directory.api.types";
import PartyForm from "../../components/PartyForm/PartyForm.vue";
import PartyMembers from "../../components/PartyMembers/PartyMembers.vue";

const { t } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.PARTY_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<PartyRow>(PARTIES, (row) => row.name);
type Row = PartyRow & { key: string | number };

const formOptions = ref<PartyOptions>();
onMounted(async () => {
  formOptions.value = await loadOptions();
});

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "party_name",
    label: t("tcf_governance.party_directory.fields.party_name"),
    sortable: true,
    filter: "text",
    card: "title",
  },
  {
    key: "name",
    label: t("tcf_governance.party_directory.fields.name"),
    sortable: true,
    filter: "text",
    card: "id",
  },
  {
    key: "kind",
    label: t("tcf_governance.party_directory.fields.kind"),
    sortable: true,
    format: (value) => t(`tcf_governance.party_directory.kinds.${String(value)}`),
  },
  {
    key: "types",
    label: t("tcf_governance.party_directory.fields.types"),
    format: (value) => (value as string[]).join(", ") || "—",
  },
  { key: "classification", label: t("tcf_governance.party_directory.fields.classification") },
  {
    key: "status",
    label: t("tcf_governance.party_directory.fields.status"),
    type: "status",
    sortable: true,
    statusRules: [
      { when: "Active", label: t("tcf_governance.common.active"), tone: "success" },
      { when: "otherwise", label: t("tcf_governance.common.inactive"), tone: "neutral" },
    ],
    card: "status",
  },
]);

// undefined: closed; null: a new party; a party: that one, loaded.
const selected = ref<PartyOut | null>();
const loadFailed = ref(false);
async function open(row: Row): Promise<void> {
  loadFailed.value = false;
  try {
    selected.value = await loadParty(row.name);
  } catch {
    loadFailed.value = true;
  }
}
const drawerOpen = computed({
  get: () => selected.value !== undefined,
  set: (value) => {
    if (!value) selected.value = undefined;
  },
});
const drawerTitle = computed(() =>
  selected.value ? selected.value.party_name : t("tcf_governance.party_directory.new"),
);

const rowActions = (row: Row): MenuItem[] => [
  {
    key: editable ? "edit" : "view",
    label: t(editable ? "tcf_governance.common.edit" : "tcf_governance.common.view"),
    icon: editable ? "edit" : "visibility",
    run: () => void open(row),
  },
];

// A new party stays open, now with its members.
function saved(value: PartyOut): void {
  selected.value = value;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.party_name }),
  });
  void list.reload();
}
function changed(value: PartyOut): void {
  selected.value = value;
}
</script>

<template>
  <section class="parties-view">
    <PageHeader
      :title="t('tcf_governance.party_directory.title')"
      :intro="t('tcf_governance.party_directory.intro')"
    >
      <template v-if="editable" #actions>
        <Button
          :label="t('tcf_governance.party_directory.new')"
          icon="add"
          severity="primary"
          fill="solid"
          :disabled="!formOptions"
          @click="selected = null"
        />
      </template>
    </PageHeader>
    <Message
      v-if="loadFailed"
      class="parties-message"
      severity="danger"
      :text="t('tcf_governance.party_directory.load_failed')"
    />
    <DataTable
      :rows="list.rows.value"
      :columns="columns"
      :total="list.total.value"
      :loading="list.loading.value"
      :label="t('tcf_governance.party_directory.title')"
      :empty-title="t('tcf_governance.party_directory.empty')"
      :sort="[{ field: 'party_name', order: 'asc' }]"
      lazy
      filter-row
      persist-key="tcf_governance.party_directory.parties"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => open(row)"
    />
    <Drawer v-model:open="drawerOpen" :title="drawerTitle" size="l">
      <Stack v-if="selected !== undefined && formOptions" gap="6">
        <PartyForm
          :key="selected?.name ?? 'new'"
          :value="selected ?? undefined"
          :options="formOptions"
          :editable="editable"
          @saved="saved"
        />
        <PartyMembers v-if="selected" :party="selected" :editable="editable" @changed="changed" />
      </Stack>
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./PartiesView.scss"></style>
