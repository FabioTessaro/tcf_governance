<script setup lang="ts">
// A legal hold's form (SEC-REC-004): what it is for, and what it covers:
// one record, every record of a doctype, or everything about a party, for a
// period if given. Records under a hold are neither disposed of nor erased.
// A released hold, and every hold for the Auditor, opens read-only.
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useI18n } from "vue-i18n";

import {
  DatePicker,
  Form,
  FormField,
  InputText,
  Select,
  SelectButton,
  TextArea,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { findParties, holdDoctypes, saveHold } from "../../api/records_management.api";
import type {
  DoctypeOption,
  LegalHoldIn,
  LegalHoldOut,
  PartyOption,
} from "../../api/records_management.api.types";

const props = defineProps<{ value?: LegalHoldOut; editable: boolean }>();
const emit = defineEmits<{ saved: [value: LegalHoldOut] }>();

const SCOPES = ["Record", "Doctype", "Party"] as const;

const { t } = useI18n();
const k = (key: string) => t(`tcf_governance.records_management.${key}`);
const changeable = computed(() => props.editable && props.value?.status !== "Released");

const value = props.value;
const data = reactive({
  title: value?.title ?? "",
  scope_type: (value?.scope_type ?? "Record") as LegalHoldIn["scope_type"],
  reference_doctype: value?.reference_doctype ?? null,
  reference_name: value?.reference_name ?? "",
  party: value?.party ?? null,
  from_date: value?.from_date ?? null,
  to_date: value?.to_date ?? null,
  reason: value?.reason ?? "",
});

const scopeOptions = computed(() =>
  SCOPES.map((scope) => ({ value: scope, label: k(`scopes.${scope}`) })),
);

const doctypes = ref<DoctypeOption[]>([]);
onMounted(async () => {
  if (changeable.value) doctypes.value = (await holdDoctypes()).items;
});
const doctypeOptions = computed(() => {
  const found = doctypes.value.map((d) => ({ value: d.value, label: d.value, meta: d.app }));
  const current = data.reference_doctype;
  return current && !found.some((o) => o.value === current)
    ? [{ value: current, label: current }, ...found]
    : found;
});

const parties = ref<PartyOption[]>(
  value?.party ? [{ value: value.party, label: value.party_name || value.party }] : [],
);
const searching = ref(false);
async function search(text: string): Promise<void> {
  searching.value = true;
  try {
    parties.value = (await findParties(text)).items;
  } finally {
    searching.value = false;
  }
}
watch(
  () => data.scope_type,
  (scope) => {
    if (scope === "Party" && changeable.value && parties.value.length <= 1) void search("");
  },
);
const partyOptions = computed(() =>
  parties.value.map((o) => ({ value: o.value, label: o.label, meta: o.value })),
);

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  const scope = data.scope_type;
  let stored: LegalHoldOut | undefined;
  const ok = await save(async () => {
    stored = await saveHold({
      name: value?.name ?? null,
      title: data.title,
      hold_owner: value?.hold_owner ?? null,
      scope_type: scope,
      reference_doctype: scope === "Party" ? null : data.reference_doctype,
      reference_name: scope === "Record" ? data.reference_name || null : null,
      party: scope === "Party" ? data.party : null,
      from_date: data.from_date,
      to_date: data.to_date,
      reason: data.reason,
    });
  });
  if (ok && stored) emit("saved", stored);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField :label="k('fields.title')" name="title" required :readonly="!changeable">
        <InputText v-model="data.title" autocomplete="off" />
      </FormField>
      <FormField :label="k('fields.scope_type')" name="scope_type" required :readonly="!changeable">
        <SelectButton v-model="data.scope_type" :options="scopeOptions" />
      </FormField>
      <FormField
        v-if="data.scope_type !== 'Party'"
        :label="k('fields.reference_doctype')"
        :helper="k('doctype_helper')"
        name="reference_doctype"
        required
        :readonly="!changeable"
      >
        <Select v-model="data.reference_doctype" :options="doctypeOptions" />
      </FormField>
      <FormField
        v-if="data.scope_type === 'Record'"
        :label="k('fields.reference_name')"
        name="reference_name"
        required
        :readonly="!changeable"
      >
        <InputText v-model="data.reference_name" autocomplete="off" />
      </FormField>
      <FormField
        v-if="data.scope_type === 'Party'"
        :label="k('fields.party')"
        name="party"
        required
        :readonly="!changeable"
      >
        <Select
          v-model="data.party"
          :options="partyOptions"
          :loading="searching"
          filter="field"
          remote
          @search="search"
        />
      </FormField>
      <FormField
        :label="k('fields.from_date')"
        :helper="k('period_helper')"
        name="from_date"
        optional
        :readonly="!changeable"
      >
        <DatePicker v-model="data.from_date" />
      </FormField>
      <FormField :label="k('fields.to_date')" name="to_date" optional :readonly="!changeable">
        <DatePicker v-model="data.to_date" />
      </FormField>
      <FormField
        :label="k('fields.reason')"
        :helper="k('reason_helper')"
        name="reason"
        required
        :readonly="!changeable"
      >
        <TextArea v-model="data.reason" />
      </FormField>
      <Button
        v-if="changeable"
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
