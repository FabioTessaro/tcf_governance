<script setup lang="ts">
// Classification levels (DOM-CLS-006, DOM-CLS-005): the scheme's levels by
// rank, with what each one demands. Security Managers add and edit them in a
// drawer; Auditors open them read-only. Levels are never deleted here:
// records carry them.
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
import { LEVELS } from "../../api/classification_levels.api";
import type { LevelOut } from "../../api/classification_levels.api.types";
import LevelForm from "../../components/LevelForm/LevelForm.vue";

const { t } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [roles.SECURITY_MANAGER, SYSTEM_MANAGER]);

const list = useTableList<LevelOut>(LEVELS, (row) => row.code);
type Row = LevelOut & { key: string | number };

const yesNo = (key: string) => [
  {
    when: true,
    label: t(`tcf_governance.classification_levels.flags.${key}`),
    tone: "info" as const,
  },
  {
    when: "otherwise" as const,
    label: t("tcf_governance.classification_levels.flags.no"),
    tone: "neutral" as const,
  },
];

const columns = computed<DataTableColumn<Row>[]>(() => [
  {
    key: "rank",
    label: t("tcf_governance.classification_levels.fields.rank"),
    sortable: true,
  },
  {
    key: "label",
    label: t("tcf_governance.classification_levels.fields.label"),
    sortable: true,
    filter: "text",
    card: "title",
  },
  {
    key: "code",
    label: t("tcf_governance.classification_levels.fields.code"),
    sortable: true,
    filter: "text",
    card: "id",
  },
  {
    key: "requires_authorisation",
    label: t("tcf_governance.classification_levels.fields.requires_authorisation"),
    type: "status",
    statusRules: yesNo("authorisation"),
  },
  {
    key: "audit_reads",
    label: t("tcf_governance.classification_levels.fields.audit_reads"),
    type: "status",
    statusRules: yesNo("audited"),
  },
  {
    key: "allowed_storage_classes",
    label: t("tcf_governance.classification_levels.fields.allowed_storage_classes"),
    format: (value) => (value as string[]).join(", ") || "—",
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

// undefined: closed; null: a new level; a row: that level.
const editing = ref<LevelOut | null>();
const open = computed({
  get: () => editing.value !== undefined,
  set: (value) => {
    if (!value) editing.value = undefined;
  },
});
const drawerTitle = computed(() =>
  editing.value ? editing.value.label : t("tcf_governance.classification_levels.levels.new"),
);

function saved(value: LevelOut): void {
  editing.value = undefined;
  showToast({
    severity: "success",
    summary: t("tcf_governance.common.saved", { name: value.label }),
  });
  void list.reload();
}
</script>

<template>
  <section class="levels-view">
    <PageHeader
      :title="t('tcf_governance.classification_levels.levels.title')"
      :intro="t('tcf_governance.classification_levels.levels.intro')"
    >
      <template v-if="editable" #actions>
        <Button
          :label="t('tcf_governance.classification_levels.levels.new')"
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
      :label="t('tcf_governance.classification_levels.levels.title')"
      :empty-title="t('tcf_governance.classification_levels.levels.empty')"
      :sort="[{ field: 'rank', order: 'asc' }]"
      lazy
      persist-key="tcf_governance.classification_levels.levels"
      :row-actions="rowActions"
      @query="list.onQuery"
      @row-click="(row: Row) => (editing = row)"
    />
    <Drawer v-model:open="open" :title="drawerTitle" size="m">
      <LevelForm
        v-if="editing !== undefined"
        :key="editing?.code ?? 'new'"
        :value="editing ?? undefined"
        :editable="editable"
        @saved="saved"
      />
    </Drawer>
  </section>
</template>

<style scoped lang="scss" src="./LevelsView.scss"></style>
