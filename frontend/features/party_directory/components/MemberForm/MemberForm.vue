<script setup lang="ts">
// A new member of a party (DOM-PTY-003): an external account that exists, or
// a new one invited by email (it gets a link to set its password). Internal
// accounts never join a party. Emits `saved` with the party.
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  Checkbox,
  Form,
  FormField,
  InputText,
  Select,
  SelectButton,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { addMember, externalUsers } from "../../api/party_directory.api";
import type { ExternalUser, PartyOut } from "../../api/party_directory.api.types";

const props = defineProps<{ party: string }>();
const emit = defineEmits<{ saved: [party: PartyOut] }>();

const { t } = useI18n();
const mode = ref<"existing" | "invite">("existing");
const modes = computed(() => [
  { value: "existing", label: t("tcf_governance.party_directory.members.existing") },
  { value: "invite", label: t("tcf_governance.party_directory.members.invite") },
]);
const data = reactive({
  user: null as string | null,
  email: "",
  first_name: "",
  last_name: "",
  member_role: "",
  is_primary: false,
});

const users = ref<ExternalUser[]>([]);
const searching = ref(false);
async function search(text: string): Promise<void> {
  searching.value = true;
  try {
    users.value = (await externalUsers(text)).items;
  } finally {
    searching.value = false;
  }
}
onMounted(() => void search(""));
const userOptions = computed(() =>
  users.value.map((user) => ({
    value: user.user,
    label: user.full_name || user.user,
    description: user.full_name ? user.user : undefined,
  })),
);

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  const invite = mode.value === "invite";
  let saved: PartyOut | undefined;
  const ok = await save(async () => {
    saved = await addMember({
      party: props.party,
      user: invite ? null : data.user,
      email: invite ? data.email : null,
      first_name: invite ? data.first_name : null,
      last_name: invite ? data.last_name || null : null,
      member_role: data.member_role || null,
      is_primary: data.is_primary,
    });
  });
  if (ok && saved) emit("saved", saved);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <SelectButton
        v-model="mode"
        :options="modes"
        :aria-label="t('tcf_governance.party_directory.members.add')"
      />
      <FormField
        v-if="mode === 'existing'"
        :label="t('tcf_governance.party_directory.fields.member')"
        name="user"
        required
      >
        <Select
          v-model="data.user"
          :options="userOptions"
          :loading="searching"
          filter="field"
          remote
          rich
          @search="search"
        />
      </FormField>
      <template v-else>
        <FormField :label="t('tcf_governance.party_directory.fields.email')" name="email" required>
          <InputText v-model="data.email" type="email" autocomplete="off" />
        </FormField>
        <FormField
          :label="t('tcf_governance.party_directory.fields.first_name')"
          name="first_name"
          required
        >
          <InputText v-model="data.first_name" autocomplete="off" />
        </FormField>
        <FormField
          :label="t('tcf_governance.party_directory.fields.last_name')"
          name="last_name"
          optional
        >
          <InputText v-model="data.last_name" autocomplete="off" />
        </FormField>
      </template>
      <FormField
        :label="t('tcf_governance.party_directory.fields.member_role')"
        :helper="t('tcf_governance.party_directory.member_role_helper')"
        name="member_role"
        optional
      >
        <InputText v-model="data.member_role" autocomplete="off" />
      </FormField>
      <Checkbox
        v-model="data.is_primary"
        :label="t('tcf_governance.party_directory.fields.is_primary')"
      />
      <Button
        :label="t('tcf_governance.party_directory.members.add')"
        :loading-label="t('tcf_governance.common.saving')"
        :loading="pending"
        type="submit"
        severity="primary"
        fill="solid"
      />
    </Stack>
  </Form>
</template>
