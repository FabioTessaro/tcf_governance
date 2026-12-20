<script setup lang="ts">
// Tightening one file policy (BE-FILE-006): a smaller size limit, a stricter
// antivirus, fewer file types than the code declares; never looser (the
// server refuses). Empty values keep the code's; Reset removes them all.
// Emits `saved` with the policy.
import { computed, reactive } from "vue";
import { useI18n } from "vue-i18n";

import { Form, FormField, InputNumber, InputTags, Select } from "@shared/components/forms";
import { Inline, Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { tighten } from "../../api/file_controls.api";
import type { PolicyRow, TighteningIn } from "../../api/file_controls.api.types";
import { MiB, formatMiB } from "../../../../shared/utils";

const props = defineProps<{ policy: PolicyRow; editable: boolean }>();
const emit = defineEmits<{ saved: [policy: PolicyRow] }>();

const { t, locale } = useI18n();
const { declared, effective } = props.policy;
const sameTypes =
  JSON.stringify(declared.allowed_types ?? null) ===
  JSON.stringify(effective.allowed_types ?? null);
const data = reactive({
  max_size: effective.max_size < declared.max_size ? effective.max_size / MiB : null,
  antivirus: effective.antivirus !== declared.antivirus ? effective.antivirus : null,
  allowed_types: sameTypes ? [] : [...(effective.allowed_types ?? [])],
});

const antivirusOptions = computed(() =>
  (["async", "required"] as const).map((value) => ({
    value,
    label: t(`tcf_governance.file_controls.antivirus.${value}`),
  })),
);
const types = (value?: string[] | null) =>
  value ? value.join(", ") : t("tcf_governance.file_controls.any_type");

const { pending, message, errors, save } = useSaveForm();
async function send(values: TighteningIn): Promise<void> {
  let saved: PolicyRow | undefined;
  const ok = await save(async () => {
    saved = await tighten(values);
  });
  if (ok && saved) emit("saved", saved);
}
const submit = () =>
  send({
    policy: props.policy.id,
    max_size: data.max_size ? Math.round(data.max_size * MiB) : null,
    antivirus: (data.antivirus as TighteningIn["antivirus"]) ?? null,
    allowed_types: data.allowed_types.length ? data.allowed_types : null,
  });
const reset = () => send({ policy: props.policy.id });
</script>

<template>
  <Stack gap="5">
    <dl class="tightening-declared">
      <dt>{{ t("tcf_governance.file_controls.fields.policy") }}</dt>
      <dd class="tightening-mono">{{ policy.id }}</dd>
      <dt>{{ t("tcf_governance.file_controls.declared.max_size") }}</dt>
      <dd>{{ formatMiB(declared.max_size, locale) }}</dd>
      <dt>{{ t("tcf_governance.file_controls.declared.antivirus") }}</dt>
      <dd>{{ t(`tcf_governance.file_controls.antivirus.${declared.antivirus}`) }}</dd>
      <dt>{{ t("tcf_governance.file_controls.declared.allowed_types") }}</dt>
      <dd>{{ types(declared.allowed_types) }}</dd>
      <dt>{{ t("tcf_governance.file_controls.fields.storage_class") }}</dt>
      <dd>{{ declared.storage_class }}</dd>
    </dl>
    <Form v-if="editable" :errors="errors" :message="message" fluid @submit="submit">
      <Stack gap="4">
        <FormField
          :label="t('tcf_governance.file_controls.fields.max_size')"
          :helper="t('tcf_governance.file_controls.max_size_helper')"
          name="max_size"
          optional
        >
          <InputNumber
            v-model="data.max_size"
            :min="0.1"
            :max="declared.max_size / MiB"
            :max-fraction-digits="1"
            suffix=" MiB"
          />
        </FormField>
        <FormField
          :label="t('tcf_governance.file_controls.fields.antivirus')"
          :helper="t('tcf_governance.file_controls.antivirus_helper')"
          name="antivirus"
          optional
        >
          <Select v-model="data.antivirus" :options="antivirusOptions" clearable />
        </FormField>
        <FormField
          :label="t('tcf_governance.file_controls.fields.allowed_types')"
          :helper="t('tcf_governance.file_controls.allowed_types_helper')"
          name="allowed_types"
          optional
        >
          <InputTags
            v-model="data.allowed_types"
            :suggestions="declared.allowed_types ?? []"
            mono
          />
        </FormField>
        <Inline gap="3">
          <Button
            :label="t('tcf_governance.file_controls.tighten')"
            :loading-label="t('tcf_governance.common.saving')"
            :loading="pending"
            type="submit"
            severity="primary"
            fill="solid"
          />
          <Button
            v-if="policy.tightened"
            :label="t('tcf_governance.file_controls.reset')"
            severity="secondary"
            fill="outlined"
            :disabled="pending"
            @click="reset"
          />
        </Inline>
      </Stack>
    </Form>
  </Stack>
</template>

<style scoped lang="scss" src="./TighteningForm.scss"></style>
