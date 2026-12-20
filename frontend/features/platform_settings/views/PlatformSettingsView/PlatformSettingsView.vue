<script setup lang="ts">
// Platform settings (DOM-SET-001…004, DOM-CAP-004): the portal's name, which
// app provides each capability, the API rate limits and how long a session
// lasts without activity. A Platform Administrator saves them; Security
// Managers and Auditors read them.
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { showToast } from "@shared/composables";
import { Message } from "@shared/components/feedback";
import {
  FieldSet,
  Form,
  FormField,
  InputNumber,
  InputText,
  Select,
} from "@shared/components/forms";
import { Grid, Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { PageHeader } from "../../../../shared/components";
import { useSaveForm } from "../../../../shared/composables";
import { loadSettings, saveSettings } from "../../api/platform_settings.api";
import type {
  CapabilityOption,
  SettingsIn,
  SettingsOut,
} from "../../api/platform_settings.api.types";

type Numbers = Omit<SettingsIn, "portal_name" | "capability_providers">;
const RATE_LIMITS = [
  "rate_limit_default",
  "rate_limit_write",
  "rate_limit_expensive",
  "rate_limit_guest",
] as const;
const SESSIONS = ["session_minutes_system_users", "session_minutes_website_users"] as const;

const { t } = useI18n();
const loaded = ref<SettingsOut>();
const failed = ref(false);
const data = reactive({
  portal_name: "",
  providers: {} as Record<string, string | null>,
  numbers: {} as Numbers,
});
const capabilities = ref<CapabilityOption[]>([]);
const editable = computed(() => loaded.value?.can_edit ?? false);

function fill(settings: SettingsOut): void {
  loaded.value = settings;
  capabilities.value = settings.capabilities;
  data.portal_name = settings.portal_name ?? "";
  data.providers = Object.fromEntries(
    settings.capabilities.map((option) => [
      option.capability,
      settings.capability_providers?.find((row) => row.capability === option.capability)?.app ??
        null,
    ]),
  );
  data.numbers = {
    rate_limit_default: settings.rate_limit_default,
    rate_limit_write: settings.rate_limit_write,
    rate_limit_expensive: settings.rate_limit_expensive,
    rate_limit_guest: settings.rate_limit_guest,
    session_minutes_system_users: settings.session_minutes_system_users,
    session_minutes_website_users: settings.session_minutes_website_users,
  };
}
onMounted(async () => {
  try {
    fill(await loadSettings());
  } catch {
    failed.value = true;
  }
});

const providerOptions = (option: CapabilityOption) =>
  option.providers.map((app) => ({ value: app, label: app }));

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  let saved: SettingsOut | undefined;
  const ok = await save(async () => {
    saved = await saveSettings({
      portal_name: data.portal_name,
      capability_providers: Object.entries(data.providers)
        .filter((entry): entry is [string, string] => Boolean(entry[1]))
        .map(([capability, app]) => ({ capability, app })),
      ...data.numbers,
    });
  });
  if (ok && saved) {
    fill(saved);
    showToast({ severity: "success", summary: t("tcf_governance.platform_settings.saved") });
  }
}
</script>

<template>
  <section class="platform-settings-view">
    <PageHeader
      :title="t('tcf_governance.platform_settings.title')"
      :intro="t('tcf_governance.platform_settings.intro')"
    />
    <Message
      v-if="failed"
      severity="danger"
      :text="t('tcf_governance.platform_settings.load_failed')"
    />
    <Form v-else-if="loaded" :errors="errors" :message="message" @submit="submit">
      <Stack gap="6" class="platform-settings-form">
        <FormField
          :label="t('tcf_governance.platform_settings.fields.portal_name')"
          :helper="t('tcf_governance.platform_settings.portal_name_helper')"
          name="portal_name"
          optional
          :readonly="!editable"
        >
          <InputText v-model="data.portal_name" autocomplete="off" />
        </FormField>
        <FieldSet :legend="t('tcf_governance.platform_settings.capabilities')">
          <Stack gap="4">
            <p v-if="!capabilities.length" class="platform-settings-note">
              {{ t("tcf_governance.platform_settings.no_capabilities") }}
            </p>
            <FormField
              v-for="(option, index) in capabilities"
              :key="option.capability"
              :label="
                t('tcf_governance.platform_settings.provider_of', { capability: option.capability })
              "
              :helper="
                option.providers.length
                  ? t('tcf_governance.platform_settings.provider_helper')
                  : t('tcf_governance.platform_settings.no_provider')
              "
              :name="`capability_providers.${index}.app`"
              optional
              :readonly="!editable || !option.providers.length"
            >
              <Select
                v-model="data.providers[option.capability]"
                :options="providerOptions(option)"
                clearable
              />
            </FormField>
          </Stack>
        </FieldSet>
        <FieldSet :legend="t('tcf_governance.platform_settings.rate_limits')">
          <Grid auto-fit>
            <FormField
              v-for="key in RATE_LIMITS"
              :key="key"
              :label="t(`tcf_governance.platform_settings.fields.${key}`)"
              :helper="t('tcf_governance.platform_settings.per_minute')"
              :name="key"
              required
              :readonly="!editable"
            >
              <InputNumber v-model="data.numbers[key]" :min="1" :max="100000" />
            </FormField>
          </Grid>
        </FieldSet>
        <FieldSet :legend="t('tcf_governance.platform_settings.sessions')">
          <Grid auto-fit>
            <FormField
              v-for="key in SESSIONS"
              :key="key"
              :label="t(`tcf_governance.platform_settings.fields.${key}`)"
              :helper="t('tcf_governance.platform_settings.minutes_helper')"
              :name="key"
              required
              :readonly="!editable"
            >
              <InputNumber v-model="data.numbers[key]" :min="15" :max="10080" />
            </FormField>
          </Grid>
        </FieldSet>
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
  </section>
</template>

<style scoped lang="scss" src="./PlatformSettingsView.scss"></style>
