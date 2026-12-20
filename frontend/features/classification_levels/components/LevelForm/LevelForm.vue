<script setup lang="ts">
// A classification level's form (DOM-CLS-006): code (fixed once made), name,
// rank (higher is more sensitive), whether reads are audited, whether users
// need an authorisation, whether search is restricted, the storage classes
// its files may use (DOM-CLS-005) and its default retention class.
// Read-only for those who may not edit (the Auditor).
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  Form,
  FormField,
  InputNumber,
  InputText,
  Select,
  ToggleSwitch,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { levelOptions, saveLevel } from "../../api/classification_levels.api";
import type { LevelOptions, LevelOut } from "../../api/classification_levels.api.types";

const props = defineProps<{ value?: LevelOut; editable: boolean }>();
const emit = defineEmits<{ saved: [value: LevelOut] }>();

const { t } = useI18n();
const isNew = props.value === undefined;
const data = reactive({
  code: props.value?.code ?? "",
  label: props.value?.label ?? "",
  rank: props.value?.rank ?? 0,
  audit_reads: props.value?.audit_reads ?? false,
  requires_authorisation: props.value?.requires_authorisation ?? false,
  restricted_search: props.value?.restricted_search ?? false,
  allowed_storage_classes: [...(props.value?.allowed_storage_classes ?? [])],
  default_retention_class: props.value?.default_retention_class ?? null,
});

const options = ref<LevelOptions>();
onMounted(async () => {
  if (props.editable) options.value = await levelOptions();
});
// Without the options (read-only), the level's own values are the choices.
const storageOptions = computed(() =>
  (options.value?.storage_classes ?? data.allowed_storage_classes).map((value) => ({
    value,
    label: value,
  })),
);
const retentionOptions = computed(
  () =>
    options.value?.retention_classes ??
    (data.default_retention_class
      ? [{ value: data.default_retention_class, label: data.default_retention_class }]
      : []),
);

const { pending, message, errors, save } = useSaveForm({
  conflict: t("tcf_governance.classification_levels.code_taken"),
});

async function submit(): Promise<void> {
  let stored: LevelOut | undefined;
  const ok = await save(async () => {
    stored = await saveLevel({ ...data, rank: data.rank ?? 0 }, isNew);
  });
  if (ok && stored) emit("saved", stored);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField
        :label="t('tcf_governance.classification_levels.fields.code')"
        :helper="isNew ? t('tcf_governance.classification_levels.code_helper') : undefined"
        name="code"
        :required="isNew"
        :readonly="!isNew || !editable"
      >
        <InputText v-model="data.code" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.classification_levels.fields.label')"
        name="label"
        required
        :readonly="!editable"
      >
        <InputText v-model="data.label" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.classification_levels.fields.rank')"
        :helper="t('tcf_governance.classification_levels.rank_helper')"
        name="rank"
        required
        :readonly="!editable"
      >
        <InputNumber v-model="data.rank" :min="0" :max="1000" />
      </FormField>
      <ToggleSwitch
        v-model="data.audit_reads"
        :label="t('tcf_governance.classification_levels.fields.audit_reads')"
        :description="t('tcf_governance.classification_levels.audit_reads_help')"
        :readonly="!editable"
      />
      <ToggleSwitch
        v-model="data.requires_authorisation"
        :label="t('tcf_governance.classification_levels.fields.requires_authorisation')"
        :description="t('tcf_governance.classification_levels.requires_authorisation_help')"
        :readonly="!editable"
      />
      <ToggleSwitch
        v-model="data.restricted_search"
        :label="t('tcf_governance.classification_levels.fields.restricted_search')"
        :description="t('tcf_governance.classification_levels.restricted_search_help')"
        :readonly="!editable"
      />
      <FormField
        :label="t('tcf_governance.classification_levels.fields.allowed_storage_classes')"
        :helper="t('tcf_governance.classification_levels.storage_helper')"
        name="allowed_storage_classes"
        optional
        :readonly="!editable"
      >
        <Select v-model="data.allowed_storage_classes" :options="storageOptions" multiple />
      </FormField>
      <FormField
        :label="t('tcf_governance.classification_levels.fields.default_retention_class')"
        name="default_retention_class"
        optional
        :readonly="!editable"
      >
        <Select v-model="data.default_retention_class" :options="retentionOptions" clearable />
      </FormField>
      <Button
        v-if="editable"
        :label="t('tcf_governance.common.save')"
        :loading-label="t('tcf_governance.common.saving')"
        :loading="pending"
        type="submit"
        severity="primary"
        fill="solid"
      />
    </Stack>
  </Form>
</template>
