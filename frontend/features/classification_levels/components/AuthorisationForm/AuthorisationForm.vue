<script setup lang="ts">
// A new authorisation (DOM-CLS-003): which account, for which level (only
// levels that require one), why, and over which period (from today unless
// given; open-ended unless an end is given). Emits `saved`.
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { DatePicker, Form, FormField, Select, TextArea } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { allLevels, findUsers, grant } from "../../api/classification_levels.api";
import type { LevelOut, UserOption } from "../../api/classification_levels.api.types";

const emit = defineEmits<{ saved: [] }>();

const { t } = useI18n();
const data = reactive({
  user: null as string | null,
  classification_level: null as string | null,
  reason: "",
  valid_from: null as string | null,
  valid_to: null as string | null,
});

const levels = ref<LevelOut[]>([]);
onMounted(async () => {
  levels.value = (await allLevels()).filter((level) => level.requires_authorisation);
});
const levelOptions = computed(() =>
  levels.value.map((level) => ({ value: level.code, label: level.label, meta: level.code })),
);

const users = ref<UserOption[]>([]);
const searching = ref(false);
async function search(text: string): Promise<void> {
  searching.value = true;
  try {
    users.value = (await findUsers(text)).items;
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
  const ok = await save(() =>
    grant({
      user: data.user ?? "",
      classification_level: data.classification_level ?? "",
      reason: data.reason,
      valid_from: data.valid_from,
      valid_to: data.valid_to,
    }),
  );
  if (ok) emit("saved");
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField
        :label="t('tcf_governance.classification_levels.fields.user')"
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
      <FormField
        :label="t('tcf_governance.classification_levels.fields.level')"
        name="classification_level"
        required
      >
        <Select v-model="data.classification_level" :options="levelOptions" />
      </FormField>
      <FormField
        :label="t('tcf_governance.classification_levels.fields.reason')"
        :helper="t('tcf_governance.classification_levels.reason_helper')"
        name="reason"
        required
      >
        <TextArea v-model="data.reason" />
      </FormField>
      <FormField
        :label="t('tcf_governance.classification_levels.fields.valid_from')"
        :helper="t('tcf_governance.classification_levels.valid_from_helper')"
        name="valid_from"
        optional
      >
        <DatePicker v-model="data.valid_from" />
      </FormField>
      <FormField
        :label="t('tcf_governance.classification_levels.fields.valid_to')"
        :helper="t('tcf_governance.classification_levels.valid_to_helper')"
        name="valid_to"
        optional
      >
        <DatePicker v-model="data.valid_to" />
      </FormField>
      <Button
        :label="t('tcf_governance.classification_levels.authorisations.grant')"
        :loading-label="t('tcf_governance.common.saving')"
        :loading="pending"
        type="submit"
        severity="primary"
        fill="solid"
      />
    </Stack>
  </Form>
</template>
