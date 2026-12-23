<script setup lang="ts">
// A retention class's form (SEC-REC-001): code (fixed once made), name, how
// long records are kept and from when, and what happens to them then. The
// doctypes and file policies that use it are listed; read-only for those
// who may not edit (the Auditor).
import { computed, reactive } from "vue";
import { useI18n } from "vue-i18n";

import {
  Form,
  FormField,
  InputNumber,
  InputText,
  Select,
  TextArea,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button, Tag } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { saveClass } from "../../api/records_management.api";
import type { RetentionClassIn, RetentionClassOut } from "../../api/records_management.api.types";

const props = defineProps<{ value?: RetentionClassOut; editable: boolean }>();
const emit = defineEmits<{ saved: [value: RetentionClassOut] }>();

const UNITS = ["years", "months", "permanent"] as const;
const TRIGGERS = ["creation", "closure", "release", "end of product life"] as const;
const DISPOSITIONS = ["destroy", "anonymise", "archive", "review"] as const;

const { t } = useI18n();
const k = (key: string) => t(`tcf_governance.records_management.${key}`);
const isNew = props.value === undefined;
const data = reactive({
  code: props.value?.code ?? "",
  label: props.value?.label ?? "",
  description: props.value?.description ?? "",
  retention_period: props.value?.retention_period ?? 10,
  period_unit: (props.value?.period_unit ?? "years") as RetentionClassIn["period_unit"],
  trigger: (props.value?.trigger ?? "creation") as RetentionClassIn["trigger"],
  disposition: (props.value?.disposition ?? "review") as RetentionClassIn["disposition"],
});

const options = (group: string, values: readonly string[]) =>
  values.map((value) => ({ value, label: k(`${group}.${value}`) }));
const unitOptions = computed(() => options("units", UNITS));
const triggerOptions = computed(() => options("triggers", TRIGGERS));
const dispositionOptions = computed(() => options("dispositions", DISPOSITIONS));
const permanent = computed(() => data.period_unit === "permanent");

const { pending, message, errors, save } = useSaveForm({ conflict: k("code_taken") });
async function submit(): Promise<void> {
  let stored: RetentionClassOut | undefined;
  const ok = await save(async () => {
    stored = await saveClass({
      new: isNew,
      code: data.code,
      label: data.label,
      description: data.description || null,
      retention_period: permanent.value ? 0 : (data.retention_period ?? 0),
      period_unit: data.period_unit,
      trigger: data.trigger,
      disposition: data.disposition,
      classification: props.value?.classification ?? null,
    });
  });
  if (ok && stored) emit("saved", stored);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField
        :label="k('fields.code')"
        :helper="isNew ? k('code_helper') : undefined"
        name="code"
        :required="isNew"
        :readonly="!isNew || !editable"
      >
        <InputText v-model="data.code" autocomplete="off" />
      </FormField>
      <FormField :label="k('fields.label')" name="label" required :readonly="!editable">
        <InputText v-model="data.label" autocomplete="off" />
      </FormField>
      <FormField :label="k('fields.description')" name="description" optional :readonly="!editable">
        <TextArea v-model="data.description" />
      </FormField>
      <FormField :label="k('fields.period_unit')" name="period_unit" required :readonly="!editable">
        <Select v-model="data.period_unit" :options="unitOptions" />
      </FormField>
      <FormField
        v-if="!permanent"
        :label="k('fields.retention_period')"
        name="retention_period"
        required
        :readonly="!editable"
      >
        <InputNumber v-model="data.retention_period" :min="1" :max="200" />
      </FormField>
      <FormField
        :label="k('fields.trigger')"
        :helper="k('trigger_helper')"
        name="trigger"
        required
        :readonly="!editable"
      >
        <Select v-model="data.trigger" :options="triggerOptions" />
      </FormField>
      <FormField
        :label="k('fields.disposition')"
        :helper="k('disposition_helper')"
        name="disposition"
        required
        :readonly="!editable"
      >
        <Select v-model="data.disposition" :options="dispositionOptions" />
      </FormField>
      <div v-if="value?.used_by.length" class="retention-class-used">
        <span class="retention-class-used-label">{{ k("fields.used_by") }}</span>
        <span class="retention-class-used-tags">
          <Tag v-for="use in value.used_by" :key="use" :label="use" />
        </span>
      </div>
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

<style scoped lang="scss" src="./RetentionClassForm.scss"></style>
