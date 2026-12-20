<script setup lang="ts">
// Rotating a client's key (BE-API-013, SEC-OBS-005): the reason goes to the
// audit trail; the new key and secret show once, here, and are never shown
// again. The old key stops working at once. Emits `rotated`.
import { computed, ref, watch } from "vue";
import { useI18n } from "vue-i18n";

import { Message, SecretReveal } from "@shared/components/feedback";
import { FormField, TextArea } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Dialog } from "@shared/components/overlays";

import { rotateKey } from "../../api/integration_clients.api";
import type { ClientOut, Credentials } from "../../api/integration_clients.api.types";

const props = defineProps<{ client?: ClientOut }>();
const open = defineModel<boolean>("open", { required: true });
const emit = defineEmits<{ rotated: [] }>();

const { t } = useI18n();
const reason = ref("");
const pending = ref(false);
const failed = ref(false);
const credentials = ref<Credentials>();

watch(open, (value) => {
  if (value) {
    reason.value = "";
    failed.value = false;
    credentials.value = undefined;
  }
});

async function primary(): Promise<void> {
  if (credentials.value) {
    open.value = false;
    return;
  }
  if (!props.client) return;
  pending.value = true;
  failed.value = false;
  try {
    credentials.value = await rotateKey(props.client.client_name, reason.value || null);
    emit("rotated");
  } catch {
    failed.value = true;
  } finally {
    pending.value = false;
  }
}

const primaryLabel = computed(() =>
  credentials.value
    ? t("tcf_governance.integration_clients.keys.done")
    : t("tcf_governance.integration_clients.keys.rotate"),
);
</script>

<template>
  <Dialog
    v-model:open="open"
    :title="
      t('tcf_governance.integration_clients.keys.rotate_title', { client: client?.client_name })
    "
    size="m"
    :primary-label="primaryLabel"
    :primary-loading="pending"
    :cancel-label="credentials ? undefined : t('tcf_governance.integration_clients.keys.cancel')"
    :closable="!credentials"
    @primary="primary"
  >
    <SecretReveal
      v-if="credentials"
      :value="credentials.api_secret"
      :label="t('tcf_governance.integration_clients.keys.secret')"
      :identifier="{
        label: t('tcf_governance.integration_clients.keys.key'),
        value: credentials.api_key,
      }"
    />
    <Stack v-else gap="4">
      <p class="rotate-key-intro">
        {{
          client?.has_key
            ? t("tcf_governance.integration_clients.keys.rotate_replaces")
            : t("tcf_governance.integration_clients.keys.rotate_first")
        }}
      </p>
      <FormField
        :label="t('tcf_governance.integration_clients.keys.reason')"
        :helper="t('tcf_governance.integration_clients.keys.reason_helper')"
        name="reason"
        optional
      >
        <TextArea v-model="reason" />
      </FormField>
      <Message
        v-if="failed"
        severity="danger"
        :text="t('tcf_governance.integration_clients.keys.rotate_failed')"
      />
    </Stack>
  </Dialog>
</template>

<style scoped lang="scss" src="./RotateKeyDialog.scss"></style>
