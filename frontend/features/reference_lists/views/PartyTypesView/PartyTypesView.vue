<script setup lang="ts">
// Party types (DOM-PTY-011): the roles a party can play. Party Managers add
// and edit them in a drawer; Auditors open them read-only. A type is turned
// off rather than deleted: parties keep the roles they had.
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { roles } from "@shared/constants";
import { DataTable, type DataTableColumn } from "@shared/components/data";
import { Drawer, type MenuItem } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useTableList } from "../../../../shared/composables";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { PARTY_TYPES } from "../../api/reference_lists.api";
import type { PartyTypeOut } from "../../api/reference_lists.api.types";
import PartyTypeForm from "../../components/PartyTypeForm/PartyTypeForm.vue";

const { t } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.PARTY_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<PartyTypeOut>(PARTY_TYPES, (row) => row.code);
type Row = PartyTypeOut & { key: string | number };

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "label",
    label: t("tcf_governance.reference_lists.fields.label"),
    sortable: true,
    filter: "text",
    card: "title",
  },
  {
    key: "code",
    label: t("tcf_governance.reference_lists.fields.code"),
    sortable: true,
    filter: "text",
    card: "id",
  },
  {
    key: "is_active",
    label: t("tcf_governance.reference_lists.fields.is_active"),
    sortable: true,
    statusRules: [
      { when: true, label: t("tcf_governance.common.active"), tone: "success" },
      { when: "otherwise", label: t("tcf_governance.common.inactive"), tone: "neutral" },
    ],
    type: "status",
    card: "status",
  },
]);

// On a wide screen a row opens from its action; on a phone, a card opens on tap.
const rowActions = (row: Row): MenuItem[] => [
  editable
    ? {
        key: "edit",
        label: t("tcf_governance.common.edit"),
        icon: "edit",
        run: () => (editing.value = row),
      }
    : {
        key: "view",
        label: t("tcf_governance.common.view"),
        icon: "visibility",
        run: () => (editing.value = row),
      },
];

// undefined: closed; null: a new type; a row: that type.
const editing = ref<PartyTypeOut | null>();
const open = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});
const drawerTitle = computed(() =>
  editing.value ? editing.value.label : t("tcf_governance.reference_lists.party_types.new"),
);

function saved(value: PartyTypeOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.label }),
  });
  void list.reload();
}
</script>

<template>
  <section class="party-types-view">
    <PageHeader
      :title="t('tcf_governance.reference_lists.party_types.title')"
      :intro="t('tcf_governance.reference_lists.party_types.intro')"
    >
      <template v-if="editable" #actions>
        <Button
          :label="t('tcf_governance.reference_lists.party_types.new')"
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
      :label="t('tcf_governance.reference_lists.party_types.title')"
      :empty-title="t('tcf_governance.reference_lists.party_types.empty')"
      lazy
      persist-key="tcf_governance.reference_lists.party_types"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => (editing = row)"
    />
    <Drawer v-model:open="open" :title="drawerTitle" size="m">
      <PartyTypeForm
        v-if="editing !== undefined"
        :key="editing?.code ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./PartyTypesView.scss"></style>
