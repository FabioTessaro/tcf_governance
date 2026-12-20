<script setup lang="ts">
// Identifier types (DOM-PTY-011): the kinds of identifier a party may hold
// (VAT number, DUNS, ...), each with an optional pattern its values must
// match. Party Managers add and edit them in a drawer; Auditors open them
// read-only.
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
import { IDENTIFIER_TYPES } from "../../api/reference_lists.api";
import type { IdentifierTypeOut } from "../../api/reference_lists.api.types";
import IdentifierTypeForm from "../../components/IdentifierTypeForm/IdentifierTypeForm.vue";

const { t } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.PARTY_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<IdentifierTypeOut>(IDENTIFIER_TYPES, (row) => row.code);
type Row = IdentifierTypeOut & { key: string | number };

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
    key: "validation_pattern",
    label: t("tcf_governance.reference_lists.fields.validation_pattern"),
    card: "value",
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
const editing = ref<IdentifierTypeOut | null>();
const open = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});
const drawerTitle = computed(() =>
  editing.value ? editing.value.label : t("tcf_governance.reference_lists.identifier_types.new"),
);

function saved(value: IdentifierTypeOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.label }),
  });
  void list.reload();
}
</script>

<template>
  <section class="identifier-types-view">
    <PageHeader
      :title="t('tcf_governance.reference_lists.identifier_types.title')"
      :intro="t('tcf_governance.reference_lists.identifier_types.intro')"
    >
      <template v-if="editable" #actions>
        <Button
          :label="t('tcf_governance.reference_lists.identifier_types.new')"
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
      :label="t('tcf_governance.reference_lists.identifier_types.title')"
      :empty-title="t('tcf_governance.reference_lists.identifier_types.empty')"
      lazy
      persist-key="tcf_governance.reference_lists.identifier_types"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => (editing = row)"
    />
    <Drawer v-model:open="open" :title="drawerTitle" size="m">
      <IdentifierTypeForm
        v-if="editing !== undefined"
        :key="editing?.code ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./IdentifierTypesView.scss"></style>
