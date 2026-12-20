<script setup lang="ts">
// A party type's form: a new one (code, label, active) or an existing one,
// whose code never changes. Read-only for those who may not edit (the
// Auditor). Emits `saved` with the stored values.
import { reactive } from "vue";
import { useI18n } from "vue-i18n";

import { Form, FormField, InputText, ToggleSwitch } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { savePartyType } from "../../api/reference_lists.api";
import type { PartyTypeOut } from "../../api/reference_lists.api.types";

const props = defineProps<{ value?: PartyTypeOut; editable: boolean }>();
const emit = defineEmits<{ saved: [value: PartyTypeOut] }>();

const { t } = useI18n();
const isNew = props.value === undefined;
const data = reactive({
  code: props.value?.code ?? "",
  label: props.value?.label ?? "",
  is_active: props.value?.is_active ?? true,
});
const { pending, message, errors, save } = useSaveForm({
  conflict: t("tcf_governance.reference_lists.code_taken"),
});

async function submit(): Promise<void> {
  let stored: PartyTypeOut | undefined;
  const ok = await save(async () => {
    stored = await savePartyType({ ...data, profile_doctype: props.value?.profile_doctype }, isNew);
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
        :label="t('tcf_governance.reference_lists.fields.is_active')"
        name="is_active"
        :readonly="!editable"
      >
        <ToggleSwitch
          v-model="data.is_active"
          :label="t('tcf_governance.reference_lists.fields.is_active_help')"
        />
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
