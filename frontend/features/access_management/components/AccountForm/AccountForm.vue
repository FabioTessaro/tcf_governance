<script setup lang="ts">
// A new internal account (SEC-BASE-010): its email address, name and
// assignable roles; by default it gets a link to set its password. External
// accounts join from their party's page instead. Emits `saved`.
import { computed, reactive } from "vue";
import { useI18n } from "vue-i18n";

import { Checkbox, Form, FormField, InputText, Select } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { createAccount } from "../../api/access_management.api";
import type { AccountOut } from "../../api/access_management.api.types";

const props = defineProps<{ assignable: readonly string[] }>();
const emit = defineEmits<{ saved: [account: AccountOut] }>();

const { t } = useI18n();
const data = reactive({
  email: "",
  first_name: "",
  last_name: "",
  roles: [] as string[],
  send_link: true,
});
const roleOptions = computed(() => props.assignable.map((role) => ({ value: role, label: role })));

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  let made: AccountOut | undefined;
  const ok = await save(async () => {
    made = await createAccount({ ...data, last_name: data.last_name || null });
  });
  if (ok && made) emit("saved", made);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField :label="t('tcf_governance.access_management.fields.email')" name="email" required>
        <InputText v-model="data.email" type="email" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.access_management.fields.first_name')"
        name="first_name"
        required
      >
        <InputText v-model="data.first_name" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.access_management.fields.last_name')"
        name="last_name"
        optional
      >
        <InputText v-model="data.last_name" autocomplete="off" />
      </FormField>
      <FormField
        :label="t('tcf_governance.access_management.fields.roles')"
        :helper="t('tcf_governance.access_management.roles_helper')"
        name="roles"
        optional
      >
        <Select v-model="data.roles" :options="roleOptions" multiple />
      </FormField>
      <Checkbox
        v-model="data.send_link"
        :label="t('tcf_governance.access_management.fields.send_link')"
        :description="t('tcf_governance.access_management.send_link_help')"
      />
      <Button
        :label="t('tcf_governance.access_management.accounts.create')"
        :loading-label="t('tcf_governance.common.saving')"
        :loading="pending"
        type="submit"
        severity="primary"
        fill="solid"
      />
    </Stack>
  </Form>
</template>
