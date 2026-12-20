<script setup lang="ts">
// A party's own values (DOM-PTY-001, 002, 005): its name, kind, status and
// classification, its types and its identifiers (VAT number, LEI…). A type
// or identifier kept keeps its dates. Emits `saved` with the party.
import { computed, reactive } from "vue";
import { useI18n } from "vue-i18n";

import { Form, FormField, InputText, Select } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { saveParty } from "../../api/party_directory.api";
import type {
  IdentifierIO,
  PartyIn,
  PartyOptions,
  PartyOut,
} from "../../api/party_directory.api.types";

const props = defineProps<{
  value?: PartyOut;
  options: PartyOptions;
  editable: boolean;
}>();
const emit = defineEmits<{ saved: [party: PartyOut] }>();

const { t } = useI18n();
const isNew = computed(() => !props.value);

const data = reactive({
  party_name: props.value?.party_name ?? "",
  kind: (props.value?.kind ?? "Organisation") as PartyIn["kind"],
  status: (props.value?.status ?? "Active") as NonNullable<PartyIn["status"]>,
  classification: props.value?.classification ?? props.options.classifications[0]?.value ?? "",
  types: (props.value?.roles ?? []).map((role) => role.party_type),
  identifiers: (props.value?.identifiers ?? []).map((row) => ({ ...row })) as IdentifierIO[],
});

const kindOptions = computed(() => [
  { value: "Organisation", label: t("tcf_governance.party_directory.kinds.Organisation") },
  { value: "Person", label: t("tcf_governance.party_directory.kinds.Person") },
]);
const statusOptions = computed(() => [
  { value: "Active", label: t("tcf_governance.common.active") },
  { value: "Inactive", label: t("tcf_governance.common.inactive") },
]);

function addIdentifier(): void {
  data.identifiers.push({
    identifier_type: props.options.identifier_types[0]?.value ?? "",
    value: "",
  });
}
function removeIdentifier(index: number): void {
  data.identifiers.splice(index, 1);
}

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  const kept = new Map((props.value?.roles ?? []).map((role) => [role.party_type, role]));
  let saved: PartyOut | undefined;
  const ok = await save(async () => {
    saved = await saveParty({
      name: props.value?.name ?? null,
      party_name: data.party_name,
      kind: data.kind,
      status: data.status,
      parent_party: props.value?.parent_party ?? null,
      classification: data.classification,
      roles: data.types.map((type) => kept.get(type) ?? { party_type: type }),
      identifiers: data.identifiers,
    });
  });
  if (ok && saved) emit("saved", saved);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField
        :label="t('tcf_governance.party_directory.fields.party_name')"
        name="party_name"
        required
        :readonly="!editable"
      >
        <InputText v-model="data.party_name" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.party_directory.fields.kind')"
        name="kind"
        required
        :readonly="!editable"
      >
        <Select v-model="data.kind" :options="kindOptions" />
      </FormField>
      <FormField
        v-if="!isNew"
        :label="t('tcf_governance.party_directory.fields.status')"
        name="status"
        required
        :readonly="!editable"
      >
        <Select v-model="data.status" :options="statusOptions" />
      </FormField>
      <FormField
        :label="t('tcf_governance.party_directory.fields.classification')"
        name="classification"
        required
        :readonly="!editable"
      >
        <Select v-model="data.classification" :options="options.classifications" />
      </FormField>
      <FormField
        :label="t('tcf_governance.party_directory.fields.types')"
        :helper="t('tcf_governance.party_directory.types_helper')"
        name="roles"
        optional
        :readonly="!editable"
      >
        <Select v-model="data.types" :options="options.party_types" multiple />
      </FormField>
      <fieldset class="party-identifiers">
        <legend>{{ t("tcf_governance.party_directory.fields.identifiers") }}</legend>
        <p v-if="!data.identifiers.length" class="party-identifiers-empty">
          {{ t("tcf_governance.party_directory.no_identifiers") }}
        </p>
        <div v-for="(row, index) in data.identifiers" :key="index" class="party-identifier">
          <FormField
            :label="t('tcf_governance.party_directory.fields.identifier_type')"
            :name="`identifiers.${index}.identifier_type`"
            required
            :readonly="!editable"
          >
            <Select v-model="row.identifier_type" :options="options.identifier_types" />
          </FormField>
          <FormField
            :label="t('tcf_governance.party_directory.fields.identifier_value')"
            :name="`identifiers.${index}.value`"
            required
            :readonly="!editable"
          >
            <InputText v-model="row.value" autocomplete="off" mono />
          </FormField>
          <Button
            v-if="editable"
            class="party-identifier-remove"
            :label="t('tcf_governance.party_directory.remove_identifier')"
            icon="delete"
            icon-only
            severity="secondary"
            fill="text"
            @click="removeIdentifier(index)"
          />
        </div>
        <Button
          v-if="editable"
          :label="t('tcf_governance.party_directory.add_identifier')"
          icon="add"
          severity="secondary"
          fill="outlined"
          @click="addIdentifier"
        />
      </fieldset>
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

<style scoped lang="scss" src="./PartyForm.scss"></style>
