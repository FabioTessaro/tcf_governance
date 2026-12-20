<script setup lang="ts">
// An integration client (BE-API-011, 012): the external system, the party it
// acts for (fixed once saved: its service account belongs to that party),
// its scopes and its rate limit. Emits `saved` with the client.
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  Form,
  FormField,
  InputNumber,
  InputTags,
  InputText,
  Select,
  TextArea,
  ToggleSwitch,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { findParties, saveClient } from "../../api/integration_clients.api";
import type { ClientOut, PartyOption } from "../../api/integration_clients.api.types";

const props = defineProps<{ value?: ClientOut; editable: boolean }>();
const emit = defineEmits<{ saved: [client: ClientOut] }>();

const SCOPE = /^[a-z][a-z0-9-]*:(read|write)$/;
const DEFAULT_RATE_LIMIT = 300;

const { t } = useI18n();
const isNew = computed(() => !props.value);
const data = reactive({
  client_name: props.value?.client_name ?? "",
  party: props.value?.party ?? (null as string | null),
  enabled: props.value?.enabled ?? true,
  rate_limit: props.value?.rate_limit ?? DEFAULT_RATE_LIMIT,
  scopes: [...(props.value?.scopes ?? [])],
  description: props.value?.description ?? "",
});

const parties = ref<PartyOption[]>(
  props.value
    ? [{ value: props.value.party, label: props.value.party_name ?? props.value.party }]
    : [],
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
onMounted(() => {
  if (isNew.value && props.editable) void search("");
});
const partyOptions = computed(() =>
  parties.value.map((party) => ({ value: party.value, label: party.label, meta: party.value })),
);

const checkScope = (value: string) =>
  SCOPE.test(value) ? undefined : t("tcf_governance.integration_clients.scope_invalid");

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  let saved: ClientOut | undefined;
  const ok = await save(async () => {
    saved = await saveClient(
      {
        client_name: data.client_name,
        party: data.party ?? "",
        enabled: data.enabled,
        rate_limit: data.rate_limit,
        scopes: data.scopes,
        description: data.description || null,
      },
      isNew.value,
    );
  });
  if (ok && saved) emit("saved", saved);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField
        :label="t('tcf_governance.integration_clients.fields.client_name')"
        :helper="isNew ? t('tcf_governance.integration_clients.name_helper') : undefined"
        name="client_name"
        :required="isNew"
        :readonly="!isNew || !editable"
      >
        <InputText v-model="data.client_name" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.integration_clients.fields.party')"
        :helper="isNew ? t('tcf_governance.integration_clients.party_helper') : undefined"
        name="party"
        :required="isNew"
        :readonly="!isNew || !editable"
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
      <ToggleSwitch
        v-model="data.enabled"
        :label="t('tcf_governance.integration_clients.fields.enabled')"
        :description="t('tcf_governance.integration_clients.enabled_help')"
        :readonly="!editable"
      />
      <FormField
        :label="t('tcf_governance.integration_clients.fields.scopes')"
        :helper="t('tcf_governance.integration_clients.scopes_helper')"
        name="scopes"
        optional
        :readonly="!editable"
      >
        <InputTags v-model="data.scopes" :validate="checkScope" mono />
      </FormField>
      <FormField
        :label="t('tcf_governance.integration_clients.fields.rate_limit')"
        :helper="t('tcf_governance.integration_clients.rate_limit_helper')"
        name="rate_limit"
        required
        :readonly="!editable"
      >
        <InputNumber v-model="data.rate_limit" :min="1" :max="100000" />
      </FormField>
      <FormField
        :label="t('tcf_governance.integration_clients.fields.description')"
        name="description"
        optional
        :readonly="!editable"
      >
        <TextArea v-model="data.description" />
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
