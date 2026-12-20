<script setup lang="ts">
// An identifier type's form: a new one (code, label, validation pattern) or
// an existing one, whose code never changes. The pattern is a regular
// expression every identifier of the type must match. Read-only for those
// who may not edit (the Auditor). Emits `saved` with the stored values.
import { reactive } from "vue";
import { useI18n } from "vue-i18n";

import { Form, FormField, InputText } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { saveIdentifierType } from "../../api/reference_lists.api";
import type { IdentifierTypeOut } from "../../api/reference_lists.api.types";

const props = defineProps<{ value?: IdentifierTypeOut; editable: boolean }>();
const emit = defineEmits<{ saved: [value: IdentifierTypeOut] }>();

const { t } = useI18n();
const isNew = props.value === undefined;
const data = reactive({
  code: props.value?.code ?? "",
  label: props.value?.label ?? "",
  validation_pattern: props.value?.validation_pattern ?? "",
});
const { pending, message, errors, save } = useSaveForm({
  conflict: t("tcf_governance.reference_lists.code_taken"),
});

async function submit(): Promise<void> {
  let stored: IdentifierTypeOut | undefined;
  const ok = await save(async () => {
    stored = await saveIdentifierType(
      { ...data, validation_pattern: data.validation_pattern || null },
      isNew,
    );
  });
  if (ok && stored) emit("saved", stored);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField
        :label="t('tcf_governance.reference_lists.fields.code')"
        :helper="isNew ? t('tcf_governance.reference_lists.code_helper') : undefined"
        name="code"
        :required="isNew"
        :readonly="!isNew || !editable"
      >
        <InputText v-model="data.code" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.reference_lists.fields.label')"
        name="label"
        required
        :readonly="!editable"
      >
        <InputText v-model="data.label" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.reference_lists.fields.validation_pattern')"
        :helper="t('tcf_governance.reference_lists.pattern_helper')"
        name="validation_pattern"
        optional
        :readonly="!editable"
      >
        <InputText v-model="data.validation_pattern" autocomplete="off" />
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
